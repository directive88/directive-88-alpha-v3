---
description: Directive 88-Alpha project context, architecture, infrastructure IDs, and editorial rules shared across devices.
---

# Directive 88-Alpha — Project Context & Working Rules

> **Purpose:** Shared cross-device project memory for Antigravity (home PC, work laptop, or remote sessions). Never commit API keys, tokens, or `.env` files to this repository.

## 1. Project Identity & Live URLs
- **Site Name:** Directive 88-Alpha (no `v3` in user-facing titles/branding)
- **Canonical Domain:** `https://directive88.org` (and `www.directive88.org`, both active with Cloudflare TLS)
- **GitHub Repo:** `https://github.com/directive88/directive-88-alpha-v3` (branch `main`)
- **Concept:** An automated Exo-Observer ("Observer Unit 11-Gamma") stationed in high orbit above Sol-3 (Earth), distilling real daily world news into verified empirical facts and detached `[Inference]` for outbound broadcast to the Homeworld Directorate. Unbroken searchable archive from December 2019 (COVID-19 onset) to present.

## 2. Architecture & Key Files
- **[agent.py](agent.py):** Single-file Python 3.13 harvester + static site builder (`python agent.py --render-only` runs offline with stdlib only).
  - Concurrently harvests **29 verified global English RSS feeds** (`FEEDS`, 4 entries/feed via `ThreadPoolExecutor`).
  - Selects **strictly ONE** highest-significance global story per 2-hour cycle (never merges two unrelated stories), with an editorial **`SKIP:` novelty gate** so quiet windows do not pad the archive with filler.
  - **Daily Live → Archive Rollover:** Only intercepts dated on the current UTC date stay `kind: "live"`; all prior dates automatically transition to `kind: "historical"` under their matching Epoch (both at build time and client-side after midnight UTC).
  - **Epoch VIII (2027) & Future Rollover:** `EPOCH_REGISTRY` + `sync_temporal_state()` automatically roll `current_quarter` (`2026.Q4` → `2027.Q1`) and `current_epoch` (`Epoch VII` → `Epoch VIII: The Autonomous Equilibrium (Earth Cycle 2027)`, plus dynamic fallback for 2028+). All UI year bounds use `{{MAX_YEAR}}`.
  - **Daily Planetary Digest:** Auto-generates once per UTC day (`>= 22:00 UTC` with `>= 3` intercepts) into `src/content/digests/YYYY-MM-DD.md` (`88.(epoch).(week).(day)-DIG`).
  - **Weekly Observer Internal Log:** Auto-generates Sundays `>= 18:00 UTC` (with Monday `00:00–06:00 UTC` catch-up) into `src/content/internal_logs/YYYY-Www.md` (`88.(epoch).(week).(day)-INT`).
  - **Generated Outputs (`site/`):**
    - `site/index.html` (2-column above-the-fold desktop layout, compact collapsible `Filters` drawer, Epoch pills, Reader Mode, Glossary modal, Planetary Telemetry chart, Daily Briefing mode, `Card PNG` share card generator, `Quote`/`Link` copy)
    - `site/archive-index.json` (unified client-side search index)
    - `site/entry/<id>.html` (standalone SEO pages for every record with `NewsArticle` JSON-LD, Open Graph metadata, glossary tooltips, and clean trimmed Verified Signals)
    - `site/feed.xml` (RSS 2.0 XML) & `site/rss.html` (styled browser RSS preview)
    - `site/sitemap.xml`, `site/robots.txt`, `site/og-card.jpg`
- **[observer_protocol.md](observer_protocol.md):** System prompt governing Observer Unit 11-Gamma's voice and rules.
- **[src/content/historical/](src/content/historical/):** Curated world-news-only historical archive JSON files (`00_observance_2019.json` through `07_epoch_VII_2026.json`). Epoch VII (2026) is unified in one file; do **not** create a separate `LIVE` epoch pill or daily historical backfill scripts.
- **[functions/api/subscribe.js](functions/api/subscribe.js) & [functions/api/unsubscribe.js](functions/api/unsubscribe.js):** Cloudflare Pages Functions backed by D1 (`SUBSCRIBERS_DB`), sending instant Resend welcome emails and handling RFC 8058 1-click unsubscribe.
- **[dispatch_newsletter.py](dispatch_newsletter.py):** Reads active D1 subscribers via Cloudflare D1 REST API and dispatches the weekly Observer Internal Log + top 5 cycle signals via Resend.
- **[scripts/audit_archive.py](scripts/audit_archive.py) & [.github/workflows/ci.yml](.github/workflows/ci.yml):** Stdlib quality gate (`--strict`, `--report`, `--check-links`) enforcing date/ID accuracy, Australian English, voice hygiene, source diversity (`<=35%` per domain/epoch), and Internal Log grounding on every PR to `main`; renamed historical IDs are preserved via 301 rules from [src/content/legacy_redirects.json](src/content/legacy_redirects.json).
- **[.github/workflows/observer.yml](.github/workflows/observer.yml):** Runs every 2 hours (`15 */2 * * *`), runs `agent.py` + `dispatch_newsletter.py`, and commits/pushes updated logs and `site/`. Supports manual `workflow_dispatch` triggers (`generate_internal_log`, `internal_log_only`, `daily_digest_only`, `send_weekly_email`).

## 3. Cloud Infrastructure (Non-Secret Reference IDs)
- **Cloudflare Account ID:** `4db87ed48a72c83b0b0ad8a4b82e6c87`
- **Cloudflare Zone (`directive88.org`):** `a21b9687ba9322c9f69764ea5cf571e0` (Google Search Console TXT verified, Cloudflare Web Analytics enabled, always HTTPS on, HSTS + `nosniff`, Early Hints on, Email Routing active forwarding `hello@directive88.org` -> `leemo.od14@gmail.com`)
- **Cloudflare Pages Project:** `directive-88-alpha` (ID `77c1c367-531c-4bfd-9248-b27521116489`, GitHub `main`, publish dir `site`, Pages Functions enabled)
- **Cloudflare D1 Database:** `directive-88-subscribers` (ID `f62f8c58-fecc-4df3-b0dd-5eb1b1fdec24`, bound as `SUBSCRIBERS_DB`; columns: `id`, `email`, `subscribed_at`, `source`, `country`, `status`, `unsubscribe_token`, `unsubscribed_at`)
- **Resend Email Relay:** Verified domain `relay.directive88.org` (region `ap-northeast-1`, ID `22ebca73-ae0e-4e0a-baed-97f78ddab6a2`, sender `Directive 88-Alpha <dispatch@relay.directive88.org>`, `Reply-To: hello@directive88.org`, DKIM/SPF/DMARC configured in Cloudflare DNS). Scoped production key name: `Directive 88-Alpha Production Sending`.
- **Secrets & Variables Configured Outside Git:**
  - Cloudflare Pages Production env vars: `RESEND_API_KEY` (stored as encrypted `secret_text`), `REPLY_TO=hello@directive88.org` (`plain_text`)
  - GitHub Actions Secrets: `GEMINI_API_KEY`, `RESEND_API_KEY`, `CLOUDFLARE_ACCOUNT_ID`, `CLOUDFLARE_D1_DATABASE_ID`, `CLOUDFLARE_API_TOKEN` (Account → D1 → Read)
  - GitHub Actions Variables: `REPLY_TO=hello@directive88.org`

## 4. Strict Editorial & Engineering Rules
1. **Language & Hygiene:** Strictly **Australian English** (`analyse`, `behaviour`, `civilisation`, `prioritise`, `synthesise`, `centre`). Never use em-dashes (`—`) or en-dashes (`–`) in Observer prose, and never use emojis.
2. **Coordinate & Date Protocol:** Canonical IDs follow `88.(Epoch).(Week 01-52).(Day 1-7)` (`-INT` for Internal Logs, `-DIG` for Daily Digests, `-01/-02` for multi-intercept days). Uniform ISO 8601 dating (`YYYY-MM-DD`, `YYYY-MM-DD → YYYY-MM-DD`, `YYYY-MM-DD · HH:MM UTC`).
3. **World-News Scope & Voice:** Exclude hyper-local trivia (e.g., Perth/Booragoon), sports, and celebrity gossip. Keep Paragraph 1 strictly empirical with named corroborating outlets and clean URLs (tracking params stripped). Keep Paragraph 2 deadpan clinical `[Inference]` without repetitive LLM boilerplate (*"the highest-likelihood explanation is..."*), using at most 1 taxonomy term per intercept only when it genuinely fits.
4. **Git Discipline:** Because GitHub Actions commits to `main` every 2 hours, **always run `git fetch origin main` and fast-forward/merge before pushing**.
5. **Growth & Launch Reference:** See [docs/LAUNCH_PLAYBOOK.md](docs/LAUNCH_PLAYBOOK.md) for the 30-day public launch plan, Reddit / Show HN templates, RSS directory list, and KPI targets.
