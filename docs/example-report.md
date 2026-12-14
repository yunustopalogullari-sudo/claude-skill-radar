# Skill Radar — 2026-12-14
**Summary:** I scanned 40 candidates and picked 5; none directly solves your outdated-library-docs problem, and these picks rest on descriptions and partial READMEs, not a code or install-script audit.

## 1. garrytan/gstack — ★143959
- **What it does:** Adds slash commands for code review, QA in a real browser, shipping PRs and guarding against destructive commands.
- **Where it helps:** Client landing pages and invoicely: `/qa` checks pages and flows such as signup and Stripe checkout in a browser.
- **Priority:** High · **Risk:** Large suite; check its browser background process and telemetry settings before enabling. Its README reports the `/gstack-ship` review panel costs about 2.4x a plain review.
- **Link:** https://github.com/garrytan/gstack

## 2. addyosmani/agent-skills — ★124678
- **What it does:** Provides engineering workflow skills, including web performance (`/webperf`) and accessibility (`/a11y`) audits.
- **Where it helps:** Client landing pages: a repeatable speed and accessibility check before handover. The excerpt shows no dedicated SEO audit.
- **Priority:** High · **Risk:** Its `/review` and `/ship` commands may overlap with gstack's, so consider installing only the audit skills.
- **Link:** https://github.com/addyosmani/agent-skills

## 3. cloudflare/security-audit-skill — ★87441
- **What it does:** Runs multi-phase security audits and independently verifies the findings.
- **Where it helps:** invoicely: a pre-release check of the code handling auth, customer invoices and Stripe billing.
- **Priority:** Medium · **Risk:** No README was supplied. Multi-phase audits may use many tokens, so run it at milestones rather than on every change.
- **Link:** https://github.com/cloudflare/security-audit-skill

## 4. D4Vinci/Scrapling — ★109387
- **What it does:** A Python web scraping framework, also tagged as an MCP server.
- **Where it helps:** shopfeed: could make price collection easier to build and maintain.
- **Priority:** Medium · **Risk:** Scraping may breach a marketplace's terms; prefer official APIs where available and don't use it to get around access blocks. Worth adopting only if your current scripts break often.
- **Link:** https://github.com/D4Vinci/Scrapling

## 5. blader/humanizer — ★80535
- **What it does:** Edits text to remove signs of AI-generated writing.
- **Where it helps:** invoicely and client landing pages: a cleanup pass on marketing copy. It edits drafts rather than providing a marketing strategy.
- **Priority:** Low · **Risk:** No README was supplied, so check the skill file before installing.
- **Link:** https://github.com/blader/humanizer

## Worth knowing (not recommended)
- [anthropics/skills](https://github.com/anthropics/skills): a possible lighter option for web app testing if gstack is more than you need.
- [JuliusBrussee/caveman](https://github.com/JuliusBrussee/caveman): aims to cut token use, but includes a local proxy, and I haven't verified its benchmark claims.
- [Leonxlnx/taste-skill](https://github.com/Leonxlnx/taste-skill): useful if your landing pages look generic, though design isn't one of your listed pain points.

---
To install one, tell Claude: "skill radar: install pick 1".
