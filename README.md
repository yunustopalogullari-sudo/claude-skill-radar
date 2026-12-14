<p align="center"><img src=".claude-plugin/icon.png" width="120" alt="Skill Radar"></p>

<h1 align="center">Skill Radar</h1>

<p align="center"><b>A daily scout for Claude Code.</b><br>
It finds new and popular skills, plugins and MCP servers on GitHub, keeps only the ones that fit
<i>your</i> projects, and tells you when you open Claude Code.</p>

---

Hundreds of Claude Code skills appear every week. You hear about a few of them from videos and
threads, install them one by one, and still miss the ones that would have saved you hours.

Skill Radar does the watching for you:

- **Once a day, in the background**, it searches GitHub for new skill, plugin and MCP repos, and for
  popular ones that are still active.
- **It ranks them against your work**: a short profile you write yourself, or, if you have none,
  your recent Claude Code project names, your `CLAUDE.md` and Claude's memory index files.
  Skills and plugins you already have are skipped.
- **The next time you open Claude Code**, Claude tells you the picks in a few lines: what each one does,
  which of your projects it helps, and the risk.
- **Say "install pick 2"** and Claude audits the repo first (scripts, hooks, MCP servers, network calls,
  prompt-injection text) and installs only the part you need, after you approve.

It never blocks your session, never installs anything on its own, and sends no telemetry.

## Install

In Claude Code (2.1.275 or later):

```
/plugin install skill-radar --marketplace yunustopalogullari-sudo/claude-skill-radar
```

On older versions:

```
/plugin marketplace add yunustopalogullari-sudo/claude-skill-radar
/plugin install skill-radar@skill-radar
```

Then restart Claude Code. The first scan starts in the background on the next start; the report
shows up the session after that (or ask Claude to "run skill radar now").

**Needs:** Python 3.9+, the `claude` CLI on your PATH, macOS or Linux (Windows: WSL or Git Bash).
Optional but recommended: the [GitHub CLI](https://cli.github.com) logged in (`gh auth login`) or a
`GITHUB_TOKEN`, for higher search limits and README reading.

## What a report looks like

This is a real report, generated for the [example profile](docs/example-profile.md) of a solo developer
with a Next.js + Supabase SaaS, some Python scraping scripts and client landing pages
([full report](docs/example-report.md)):

> **Summary:** I scanned 40 candidates and picked 5 …
>
> **1. anthropics/skills — ★207920**
> - **What it does:** Anthropic's public skill collection, including skills for web app testing.
> - **Where it helps:** invoicely: check sign-up, invoice and Stripe test-mode checkout flows in a real browser.
> - **Priority:** High · **Risk:** Install only the skills you need, and check each one's license.
>
> **4. D4Vinci/Scrapling — ★109388**
> - **Where it helps:** shopfeed: a candidate for the price-pulling scripts if your current scrapers break often.
> - **Risk:** Check each marketplace's terms, prefer official APIs …

## Use it

Just talk to Claude:

| You say | What happens |
|---|---|
| "any new skills for me?" | shows the latest report |
| "run skill radar now" | scans immediately (1–3 minutes) |
| "skill radar: install pick 2" | audits the repo, shows what it found, installs after your OK |
| "tell skill radar I mostly do Rust and embedded now" | updates your profile |
| "pause skill radar" | stops the daily scan until you resume it |

## Make the picks better

Write a few lines about your work in `~/.config/skill-radar/profile.md`:

```markdown
- invoicely: Next.js 15 + Supabase SaaS, Stripe billing, deployed on Vercel
- Python scripts that scrape prices and email a daily summary
Recurring pain: outdated library docs, marketing copy, browser testing
```

Settings in `~/.config/skill-radar/config.json` (all optional):

```json
{ "language": "auto", "model": "sonnet", "max_picks": 7, "notify": true, "auto_profile": true }
```

`language: "auto"` writes the report in the language your profile is written in.
`model` is any model name `claude -p --model` accepts; `haiku` is cheaper.

## How it works

```
SessionStart hook (startup) ──► newest unseen report? ──► into Claude's context, once
          │
          └─► no report today? ──► background: scan.py
                                     ├─ 11 GitHub searches (new + popular, last 7–14 days)
                                     ├─ drop forks, archived repos, repos it already showed you
                                     ├─ read the top READMEs
                                     └─ one `claude -p` call, no tools: rank against your profile
                                            └─► ~/.claude/skill-radar/reports/YYYY-MM-DD.md
```

- A repo it recommended never comes back. A repo it rejected may come back after 21 days.
- The ranking call runs with all tools disabled and treats READMEs as untrusted data. Claude answers
  in JSON; every pick must be a repo the scan actually found, and links and stars come from GitHub,
  not from the model. The report reaches your next session marked as untrusted data.
- Only one scan runs at a time, even with several sessions open.
- One scan uses one Claude call of roughly 25k input tokens, from your own Claude plan or API key.

## Privacy

Stays on your machine: reports, state, your profile.

Leaves your machine:
- GitHub search and README requests (`api.github.com`).
- The ranking prompt that your own `claude -p` sends to Anthropic. It contains the candidate READMEs,
  the names of your installed skills and plugins, and **either** your `profile.md` **or**, when you
  have not written one, an excerpt of `~/.claude/CLAUDE.md` (3,000 characters), your recent Claude Code
  project folder names and your Claude memory index files (`MEMORY.md`, up to 9,000 characters).

Writing a `profile.md` replaces all the automatic sources. To send nothing about yourself at all, set
`"auto_profile": false` and leave `profile.md` empty. No telemetry; nothing goes anywhere else.

## Uninstall

```
/plugin uninstall skill-radar
rm -rf ~/.claude/skill-radar ~/.config/skill-radar
```

## Development

```
python3 -m unittest discover -s tests
python3 skills/skill-radar/scripts/scan.py --dry-run   # list candidates without calling Claude
claude plugin validate .
```

Issues and pull requests are welcome.

## License

MIT
