# Skill Radar — 2026-12-14
**Summary:** I scanned 40 candidates and picked 5; none of the picks directly solves your outdated library docs problem.

## 1. anthropics/skills — ★207920
- **What it does:** Anthropic's public skill collection, including skills for web app testing and other technical tasks.
- **Where it helps:** invoicely: use the web app testing skill to check sign-up, invoice and Stripe test-mode checkout flows in a real browser.
- **Priority:** High · **Risk:** Install only the skills you need, and check each one's license because not all are necessarily open source.
- **Link:** https://github.com/anthropics/skills

## 2. addyosmani/agent-skills — ★124679
- **What it does:** Engineering workflow skills with commands for testing, review, web performance audits and accessibility.
- **Where it helps:** Client landing pages: the web performance and accessibility audits help with load times and page quality, though they are not a full SEO audit.
- **Priority:** Medium · **Risk:** The full lifecycle workflow is more than a small static page needs and can add token cost.
- **Link:** https://github.com/addyosmani/agent-skills

## 3. blader/humanizer — ★80540
- **What it does:** An editing skill that removes signs of AI-generated writing from English text.
- **Where it helps:** Client landing pages: makes drafted headlines and marketing copy sound more natural.
- **Priority:** Medium · **Risk:** Narrow scope: it edits drafts rather than planning marketing copy, and you should check that claims keep their meaning.
- **Link:** https://github.com/blader/humanizer

## 4. D4Vinci/Scrapling — ★109388
- **What it does:** A Python web scraping framework that covers single requests through full crawls and offers an MCP server.
- **Where it helps:** shopfeed: a candidate for the price-pulling scripts if your current scrapers break often.
- **Priority:** Medium · **Risk:** Check each marketplace's terms, prefer official APIs, and do not use it to get around access protections.
- **Link:** https://github.com/D4Vinci/Scrapling

## 5. cloudflare/security-audit-skill — ★87445
- **What it does:** A multi-phase security audit skill that reports findings with a second, independent check.
- **Where it helps:** invoicely: review authentication, Supabase data access and Stripe billing code before releases.
- **Priority:** Medium · **Risk:** A full audit of a medium repo is listed at about $17-51 and 1-2.5 hours, so run it at milestones; confirm findings yourself.
- **Link:** https://github.com/cloudflare/security-audit-skill

### Worth knowing (not recommended)
- [garrytan/gstack](https://github.com/garrytan/gstack): Offers real-browser QA and code review, but it is a broad bundle that overlaps with the picks above, and its review panel costs more than a single review.
- [JuliusBrussee/caveman](https://github.com/JuliusBrussee/caveman): Aims to cut token use, but it includes a local proxy in your agent's traffic and its benchmarks are self-reported.
- [cheaper-inference/OmniRoute](https://github.com/cheaper-inference/OmniRoute): Free-model routing could send client or customer code to many third-party providers, so the savings are not worth that exposure without careful review.

---
To install one, say "skill radar: install pick 1" (or the number you want).
