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
- **[agent.py](agent.py) + [site_builder/](site_builder/):** Python 3.13 harvester (`agent.py`) + modular stdlib-only static site renderer (`site_builder/render.py`, `templates_*.py`, `og_cards.py`). `python agent.py --render-only` runs completely offline with stdlib only.
  - Concurrently harvests **29 verified global English RSS feeds** (`FEEDS`, 4 entries/feed via `ThreadPoolExecutor`).
  - Selects **strictly ONE** highest-significance global story per 2-hour cycle (never merges two unrelated stories), with an editorial **`SKIP:` novelty gate** so quiet windows do not pad the archive with filler.
  - **Rolling Last 24h Front Page & Daily Rollover:** Homepage leads with a rolling **Last 24 Hours** briefing (immune to `00:00 UTC` empty-day gaps), followed by a **Featured Directorate Briefing** showcase and a refined **Archive Search Explorer** that lazy-loads `site/archive-index.json` on demand. Underlying records dated prior to the current UTC date still roll from `kind: "live"` to `kind: "historical"`.
  - **Epoch VIII (2027) & Future Rollover:** `EPOCH_REGISTRY` + `sync_temporal_state()` automatically roll `current_quarter` (`2026.Q4` → `2027.Q1`) and `current_epoch` (`Epoch VII` → `Epoch VIII: The Autonomous Equilibrium (Earth Cycle 2027)`, plus dynamic fallback for 2028+). All UI year bounds use `{{MAX_YEAR}}`.
  - **Daily Planetary Digest:** Auto-generates once per UTC day (`>= 22:00 UTC` with `>= 3` intercepts) into `src/content/digests/YYYY-MM-DD.md` (`88.(epoch).(week).(day)-DIG`).
  - **Weekly Observer Internal Log:** Auto-generates Sundays `>= 18:00 UTC` (with Monday `00:00–06:00 UTC` catch-up) into `src/content/internal_logs/YYYY-Www.md` (`88.(epoch).(week).(day)-INT`).
  - **Generated Outputs (`site/`):**
    - `site/index.html` (Clean Sans + Scanlines-Off default on Phosphor palette, accessible `How It Works` strip, rolling Last 24h front page, Featured Directorate card, lazy-loaded archive search, `Subscribe` → `Quick Orbital Jumps` → `Orbital Track` sidebar, mobile inline Subscribe, native `navigator.share` + `Card PNG` + `Quote`)
    - `site/archive-index.json` (lazy-loaded unified client-side search index)
    - `site/entry/<id>.html` & `site/directorate/<id>.html` (standalone SEO pages with `NewsArticle` + `isBasedOn` / `Article` JSON-LD, per-page stdlib 1200x630 PNG OG cards under `site/og/`, native Share, and Daily/Weekly/Both Subscribe)
    - `site/feed.xml` (RSS 2.0 XML) & `site/rss.html` (styled browser RSS preview)
    - `site/sitemap.xml`, `site/robots.txt`, `site/og-card.jpg`, `site/og/{entry,directorate}/*.png`
- **[observer_protocol.md](observer_protocol.md):** System prompt governing Observer Unit 11-Gamma's voice and rules.
- **[src/content/historical/](src/content/historical/):** Curated world-news-only historical archive JSON files (`00_observance_2019.json` through `07_epoch_VII_2026.json`). Epoch VII (2026) is unified in one file; do **not** create a separate `LIVE` epoch pill or daily historical backfill scripts.
- **[functions/api/subscribe.js](functions/api/subscribe.js) & [functions/api/unsubscribe.js](functions/api/unsubscribe.js):** Cloudflare Pages Functions backed by D1 (`SUBSCRIBERS_DB`), supporting `weekly`, `daily`, and `both` email cadence (`docs/migrations/002_add_subscriber_cadence.sql`), sending tailored Resend welcome emails, and handling RFC 8058 1-click unsubscribe.
- **[dispatch_newsletter.py](dispatch_newsletter.py):** Reads active D1 subscribers via Cloudflare D1 REST API and dispatches both the **Weekly Observer Internal Log** (`weekly`/`both`) and the **Daily Planetary Digest** (`daily`/`both`) via Resend.
- **[scripts/audit_archive.py](scripts/audit_archive.py) & [.github/workflows/ci.yml](.github/workflows/ci.yml):** Stdlib quality gate (`--strict`, `--report`, `--check-links`) enforcing date/ID accuracy, Australian English, voice hygiene, source diversity (`<=35%` per domain/epoch), and Internal Log grounding on every PR to `main`; renamed historical IDs are preserved via 301 rules from [src/content/legacy_redirects.json](src/content/legacy_redirects.json).
- **[.github/workflows/observer.yml](.github/workflows/observer.yml):** Runs every 2 hours (`15 */2 * * *`), runs `agent.py` + `dispatch_newsletter.py`, and commits/pushes updated logs and `site/`. Supports manual `workflow_dispatch` triggers (`generate_internal_log`, `internal_log_only`, `daily_digest_only`, `send_weekly_email`, `send_daily_email`).

## 3. Cloud Infrastructure
Non-secret Cloudflare, D1, Resend and secret-name references live in [docs/INFRASTRUCTURE.md](docs/INFRASTRUCTURE.md). Read it only when a task touches infrastructure.

## 4. Strict Editorial & Engineering Rules
1. **Language & Hygiene:** Strictly **Australian English** (`analyse`, `behaviour`, `civilisation`, `prioritise`, `synthesise`, `centre`). Never use em-dashes (`—`) or en-dashes (`–`) in Observer prose, and never use emojis.
2. **Coordinate & Date Protocol:** Canonical IDs follow `88.(Epoch).(Week 01-52).(Day 1-7)` (`-INT` for Internal Logs, `-DIG` for Daily Digests, `-01/-02` for multi-intercept days). Uniform ISO 8601 dating (`YYYY-MM-DD`, `YYYY-MM-DD → YYYY-MM-DD`, `YYYY-MM-DD · HH:MM UTC`).
3. **World-News Scope & Voice:** Exclude hyper-local trivia (e.g., Perth/Booragoon), sports, and celebrity gossip. Keep Paragraph 1 strictly empirical with named corroborating outlets and clean URLs (tracking params stripped). Keep Paragraph 2 deadpan clinical `[Inference]` (beginning once with `[Inference] `) without repetitive LLM boilerplate (*"the highest-likelihood explanation is..."*), written strictly in plain institutional English with no sci-fi lore lexicon or first-person narrator commentary.
4. **Git Discipline:** Because GitHub Actions commits to `main` every 2 hours, **always run `git fetch origin main` and fast-forward/merge before pushing**.
5. **Growth & Launch Reference:** See [docs/LAUNCH_PLAYBOOK.md](docs/LAUNCH_PLAYBOOK.md) for the 30-day public launch plan, Reddit / Show HN templates, RSS directory list, and KPI targets.

## 5. Agent Working Style (Low-Token Mode)
- No subagents or parallel agents unless the user explicitly asks.
- Use scripts for bulk edits and `python3 scripts/audit_archive.py --strict` for validation instead of reading large JSON files.
- Keep command output small (`head`, `rg`, short summaries); never dump whole files or the archive.
- Avoid browser and web search unless live data is required; never fabricate URLs.
- Batch related commands, work in small checkpoints, keep replies brief.
