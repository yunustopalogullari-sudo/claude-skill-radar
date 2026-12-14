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
        seen = {"p/picked": {"date": "2026-01-01", "status": "picked"},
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
    def test_count_picks_ignores_other_headings(self):
        report = "# Skill Radar\n## 1. a/b — ★1\n## 2. c/d — ★2\n## Worth knowing\n"
        self.assertEqual(scan.count_picks(report), 2)

    def test_update_seen(self):
        seen = scan.update_seen({}, [{"name": "a/b"}, {"name": "c/d"}], "## 1. a/b", TODAY)
        self.assertEqual(seen["a/b"]["status"], "picked")
        self.assertEqual(seen["c/d"]["status"], "rejected")

    def test_queries_use_dates(self):
        qs = scan.build_queries(TODAY)
        self.assertTrue(any("created:>2026-11-30" in q for q, _ in qs))
        self.assertTrue(all(isinstance(n, int) and n <= 30 for _, n in qs))


if __name__ == "__main__":
    unittest.main()
