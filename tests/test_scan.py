import datetime as dt
import importlib.util
import os
import pathlib
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
os.environ["SKILL_RADAR_HOME"] = tempfile.mkdtemp()
spec = importlib.util.spec_from_file_location("scan", ROOT / "skills/skill-radar/scripts/scan.py")
scan = importlib.util.module_from_spec(spec)
spec.loader.exec_module(scan)

TODAY = dt.date(2026, 12, 14)
CFG = dict(scan.DEFAULTS)


def item(name, stars, **kw):
    base = {"full_name": name, "html_url": f"https://github.com/{name}", "stargazers_count": stars,
            "description": "d", "topics": [], "created_at": "2026-12-10T00:00:00Z",
            "pushed_at": "2026-12-13T00:00:00Z", "language": "Python"}
    base.update(kw)
    return base


class CollectTests(unittest.TestCase):
    def test_dedupes_sorts_and_skips_forks_and_archived(self):
        results = {"q1": [item("a/x", 10), item("b/y", 500), item("c/fork", 9, fork=True)],
                   "q2": [item("a/x", 10), item("d/old", 99, archived=True), item("e/z", 50)]}
        got, errors = scan.collect(lambda q, n: results[q], [("q1", 5), ("q2", 5)], {}, TODAY, CFG)
        self.assertEqual([c["name"] for c in got], ["b/y", "e/z", "a/x"])
        self.assertEqual(errors, [])

    def test_failed_query_is_reported_not_fatal(self):
        def search(q, n):
            if q == "bad":
                raise RuntimeError("rate limit")
            return [item("a/x", 1)]
        got, errors = scan.collect(search, [("bad", 5), ("ok", 5)], {}, TODAY, CFG)
        self.assertEqual(len(got), 1)
        self.assertIn("rate limit", errors[0])

    def test_seen_rules(self):
        seen = {"p/picked": {"date": "2026-01-01", "status": "picked"}, "bad": None,
                "r/recent": {"date": "2026-12-10", "status": "rejected"},
                "r/old": {"date": "2026-10-01", "status": "rejected"}}
        items = [item("p/picked", 5), item("r/recent", 5), item("r/old", 5), item("n/new", 5)]
        got, _ = scan.collect(lambda q, n: items, [("q", 9)], seen, TODAY, CFG)
        self.assertEqual(sorted(c["name"] for c in got), ["n/new", "r/old"])

    def test_max_candidates(self):
        cfg = dict(CFG, max_candidates=2)
        got, _ = scan.collect(lambda q, n: [item(f"o/{i}", i) for i in range(5)], [("q", 9)], {}, TODAY, cfg)
        self.assertEqual([c["name"] for c in got], ["o/4", "o/3"])


class ReportTests(unittest.TestCase):
    CANDS = [{"name": "Good/Repo", "url": "https://github.com/Good/Repo", "stars": 10},
             {"name": "other/tool", "url": "https://github.com/other/tool", "stars": 5}]

    def test_parse_answer_tolerates_fences(self):
        self.assertEqual(scan.parse_answer('```json\n{"picks": []}\n```')["picks"], [])
        with self.assertRaises(ValueError):
            scan.parse_answer("no json here")

    def test_validate_drops_unknown_repos_and_uses_github_data(self):
        data = {"picks": [{"name": "evil/typosquat", "what": "x"},
                          {"name": "good/repo", "what": "w", "where": "p", "priority": "High", "risk": "r"},
                          {"name": "good/repo", "what": "duplicate"}],
                "worth_knowing": [{"name": "other/tool", "note": "n"}, {"name": "nope/x", "note": "n"}]}
        r = scan.validate(data, self.CANDS, 7)
        self.assertEqual([p["name"] for p in r["picks"]], ["Good/Repo"])
        self.assertEqual(r["picks"][0]["url"], "https://github.com/Good/Repo")
        self.assertEqual([w["name"] for w in r["worth"]], ["other/tool"])

    def test_clean_blocks_fake_structure(self):
        dirty = "line one\n## 9. fake/heading\n<script>alert(1)</script>"
        out = scan._clean(dirty)
        self.assertNotIn("\n", out)
        self.assertNotIn("<", out)

    def test_render_and_seen(self):
        data = {"summary": "s", "picks": [{"name": "good/repo", "what": "w", "where": "p",
                                           "priority": "High", "risk": "r"}],
                "worth_knowing": [{"name": "other/tool", "note": "n"}]}
        r = scan.validate(data, self.CANDS, 7)
        md = scan.render(r, TODAY)
        self.assertIn("## 1. Good/Repo — ★10", md)
        self.assertIn("https://github.com/Good/Repo", md)
        seen = scan.update_seen({}, self.CANDS + [{"name": "x/y"}], scan.picked_names(r), TODAY)
        self.assertEqual(seen["good/repo"]["status"], "picked")
        self.assertEqual(seen["other/tool"]["status"], "picked")
        self.assertEqual(seen["x/y"]["status"], "rejected")

    def test_retry_after(self):
        self.assertEqual(scan.retry_after_seconds("5"), 5)
        self.assertEqual(scan.retry_after_seconds("9999"), 120)
        self.assertEqual(scan.retry_after_seconds("garbage"), 30)
        self.assertEqual(scan.retry_after_seconds(None), 30)

    def test_null_fields_do_not_crash(self):
        it = item("n/ull", 3, pushed_at=None, created_at=None, description=None, topics=None)
        got, _ = scan.collect(lambda q, n: [it], [("q", 5)], {}, TODAY, CFG)
        self.assertEqual(got[0]["pushed"], "")

    def test_queries_use_dates(self):
        qs = scan.build_queries(TODAY)
        self.assertTrue(any("created:>2026-11-30" in q for q, _ in qs))
        self.assertTrue(all(isinstance(n, int) and n <= 30 for _, n in qs))


if __name__ == "__main__":
    unittest.main()
