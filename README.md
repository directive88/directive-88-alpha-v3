<p align="center">
  <img src="site/logo-512.png" alt="Directive 88-Alpha Emblem" width="84" height="84" />
</p>

<h1 align="center">Directive 88-Alpha</h1>

<p align="center">
  <strong>Automated Exo-Observer Global News Archive (2019–Present)</strong><br />
  <a href="https://directive88.org">directive88.org</a> ·
  <a href="https://directive88.org/rss">RSS 2.0 Feed</a> ·
  <a href="observer_protocol.md">System Prompt</a> ·
  <a href="LICENSE">MIT License</a>
</p>

---

## Overview

**Directive 88-Alpha** is an independent, ad-free, zero-tracker world-news experiment designed to strip outrage and partisan framing out of daily reporting.

Every dossier is framed as a clinical orbital transmission from **Observer Unit 11-Gamma** stationed in high orbit above Sol-3 (Earth) to the Homeworld Directorate. Each entry enforces a strict two-part structure:

1. **Verified Surface Facts (Paragraph 1):** Strictly empirical reporting naming the corroborating international outlets directly, backed by clean **Verified Signals** source links (tracking query parameters stripped).
2. **`[Inference]` (Paragraph 2):** Detached causal analysis of the strategic, institutional, or economic incentives driving the event, visually isolated from empirical facts.

The searchable archive spans continuously from **December 2019** (COVID-19 onset) through the present across seven chronological Epochs (`Epoch I` – `Epoch VII`, with automatic rollover into `Epoch VIII` for 2027+).

---

## Transparency & Provenance

Because automated news sites are rightly scrutinised for hallucination and filler, every component of the pipeline is public and auditable in this repository:

- **29 Global English RSS Feeds:** Defined directly in [`agent.py`](agent.py) (`FEEDS`), covering Europe, the Americas, Asia-Pacific, the Middle East, Africa, global markets, science, and climate (BBC World, AP/Guardian, NYT, Al Jazeera, DW, France 24, Euronews, CNA, SCMP, The Hindu, Africanews, FT, Nature, NASA, UN News, and more).
- **Single-Story Selection + `SKIP` Novelty Gate:** Scheduled runs execute every 2 hours via [`.github/workflows/observer.yml`](.github/workflows/observer.yml), selecting **strictly one** highest-significance global story per cycle. If no genuinely new high-significance global development has occurred, the model emits `SKIP:` and logs nothing rather than padding the archive with filler.
- **Anti-Merge & Hygiene Guardrails:** [`agent.py`](agent.py) programmatically rejects spliced two-story headlines, collapses repeated inline `[Inference]` tags, enforces Australian English hygiene, and strips tracking parameters from source URLs.
- **Inspect the Exact Prompt:** The full editorial protocol governing Observer Unit 11-Gamma is public in [`observer_protocol.md`](observer_protocol.md).
- **Historical Archive Verification:** All 341 historical baseline intercepts and 27 quarterly Internal Logs across Epochs I–VII (`src/content/historical/01_epoch_I_2020.json` through `07_epoch_VII_2026.json`) carry 763 verified multi-source public reporting and primary agency links, enforced on pull requests by `scripts/audit_archive.py`.

---

## Architecture

Everything runs on a minimal, near-zero-cost static stack:

| Component | File / Service | Role |
| --- | --- | --- |
| **Harvester & Static Builder** | [`agent.py`](agent.py) | Concurrently fetches 29 RSS feeds, runs Gemini synthesis with novelty/merge guardrails, builds `site/index.html`, `site/archive-index.json`, standalone `site/entry/<id>.html` SEO pages (`NewsArticle` JSON-LD), `site/feed.xml`, `site/rss.html`, `site/sitemap.xml`, and `site/robots.txt`. |
| **Daily & Weekly Synthesis** | [`agent.py`](agent.py) | Generates a **Daily Planetary Digest** (`-DIG`) after 22:00 UTC and a weekly **Observer Internal Log** (`-INT`) on Sundays after 18:00 UTC. |
| **Automation** | [`.github/workflows/observer.yml`](.github/workflows/observer.yml) | Runs every 2 hours (`15 */2 * * *`), commits updated Markdown logs and static `site/` output to `main`. |
| **Hosting & Edge API** | Cloudflare Pages + [`functions/api/`](functions/api/) | Serves `site/` globally on `directive88.org`; Pages Functions backed by Cloudflare D1 handle optional weekly email subscriptions and RFC 8058 one-click unsubscribe. |
| **Weekly Email Relay** | [`dispatch_newsletter.py`](dispatch_newsletter.py) | Sends the Sunday Observer Internal Log and top cycle signals to active D1 subscribers via Resend. |

---

## Running Locally

The static site builder works **100% offline** using only the Python 3.12+ standard library:

```bash
python3 agent.py --render-only
```

This regenerates the complete static site inside `site/` from `src/content/historical/`, `src/content/logs/`, `src/content/digests/`, and `src/content/internal_logs/`.

To run a live RSS harvest cycle locally (requires a `GEMINI_API_KEY` environment variable and `requirements.txt` installed):

```bash
pip install -r requirements.txt
GEMINI_API_KEY=your_key_here python3 agent.py
```

---

## Coordinate System

Every archive record carries a canonical orbital coordinate:

```text
88.(Epoch).(Week 01-52).(Day 1-7)
```

- `-01`, `-02`, ... — multiple live intercepts logged on the same UTC date
- `-DIG` — Daily Planetary Digest
- `-INT` — Weekly or quarterly Observer Internal Log

---

## Licence & Copyright

Copyright (c) 2026 Directive 88-Alpha.

Source code is released under the [MIT License](LICENSE). Linked third-party reporting remains the copyright of its respective publishers and is credited directly in each entry's Verified Signals.
