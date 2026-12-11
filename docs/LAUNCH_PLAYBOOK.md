# Directive 88-Alpha — 30-Day Public Launch & Growth Playbook

> **Positioning Thesis:** Do **not** pitch Directive 88-Alpha as "another AI news aggregator." Pitch it as **an antidote to outrage-driven news**: an unbroken, ad-free behavioural record of Earth from December 2019 to today, logged by an orbiting non-terrestrial observer that strictly separates verified surface facts (29 global outlets) from cold `[Inference]`.

---

## Pre-Launch Final 10-Minute Checklist (Do Before Posting Anywhere)

- [ ] **Revoke temporary Resend key:** Delete the temporary **`Agent setup`** full-access key at https://resend.com/api-keys (keep `Directive 88-Alpha Production Sending`).
- [ ] **Test GitHub Actions weekly dispatch once:** Go to `Actions → Directive 88-Alpha Exo-Observer → Run workflow`, tick **`send_weekly_email`**, and verify your inbox receives the email cleanly via GitHub Secrets.
- [ ] **Re-ping sitemap in Google Search Console:** Open `Search Console → Sitemaps` and confirm `https://directive88.org/sitemap.xml` shows `Success` (indexing all 372+ URLs, including standalone `/entry/<id>.html` pages with `NewsArticle` schema).
- [ ] **Prepare 3 fresh visual assets:**
  1. Download a fresh **`Card PNG`** from today's 4-source live intercept (`88.VII.50.5` — *Putin Warns Europe of Wider War and Expands Kaliningrad Forces*).
  2. Download the iconic **`Card PNG`** from Epoch I (`88.I.11.3` — *WHO Declares Global Pandemic and Cross-Border Aviation Halts*).
  3. Take one crisp full-viewport screenshot of the redesigned https://directive88.org homepage.

---

## Phase 1 (Days 1–7): High-Leverage Launch Wave

> **Timing Rule (Critical for Perth / UTC+8):** Post during **US East Coast morning / Europe afternoon** — **13:00–15:00 UTC** (**9:00 PM – 11:00 PM AWST**).

### Day 1 — `r/SideProject` (Primary Launch)
- **Format:** Text post with your homepage screenshot or `Card PNG` attached.
- **Title:**
  > I built an automated "Exo-Observer" news site that logs daily Earth events as transmissions to its home planet — verified facts separated from cold `[Inference]`, archived back to Dec 2019
- **Body:**
  > I got burnt out on outrage-bait news cycles, so I built **Directive 88-Alpha** (https://directive88.org).
  >
  > The premise: **Observer Unit 11-Gamma** sits in high orbit above Sol-3 (Earth) and beams clinical field dossiers back to the Homeworld Directorate. Every 2 hours it scans **29 international RSS feeds** (BBC, NYT, Guardian, Al Jazeera, DW, France 24, Euronews, CNA, SCMP, The Hindu, Africanews, FT, Nature, NASA, UN News, etc.), picks the single most consequential global story, and splits it strictly into two parts:
  > 1. **Verified Surface Facts** — citing the corroborating outlets directly with clean source links.
  > 2. **`[Inference]`** — a detached causal read of the strategic or economic incentives driving what happened.
  >
  > **What's inside:**
  > - **Full searchable archive from Dec 2019 (COVID onset) to today** grouped by Epochs (Epoch I–VII, auto-ready for Epoch VIII in 2027)
  > - **Weekly Observer Internal Logs** (every Sunday 18:00 UTC) + **Daily Planetary Digests**
  > - **Daily Briefing mode**, **Planetary Telemetry** topic-shift chart, **RSS 2.0 feed**, `Card PNG` share generator, and zero ads/trackers
  >
  > **Stack (~$0/mo):** Single Python builder + GitHub Actions cron → static HTML + client-side JSON index on Cloudflare Pages + D1 & Resend for free weekly email dispatches.
  >
  > Genuine question for feedback: does the clinical alien-relay voice make global news calmer and more readable for you, or would you tweak anything in the format?

### Day 2 — Hacker News (**Show HN**) — *Highest Quality Traffic Potential*
- **URL:** `https://directive88.org`
- **Title:** `Show HN: Directive 88-Alpha – An exo-observer world news archive (2019–present)`
- **First Comment (post within 60 seconds):**
  > Hi HN — I built Directive 88-Alpha as an experiment in stripping outrage and partisan framing out of daily world news by presenting Earth events as clinical orbital dispatches from an extraterrestrial observer ("Unit 11-Gamma").
  >
  > A few design decisions I'd love feedback on:
  > - **Hard separation of fact vs. `[Inference]`:** Every entry pulls from 29 global RSS feeds across Europe, Americas, Asia-Pacific, Middle East/Africa, markets, science, and climate, cross-references corroborating outlets in Paragraph 1, and isolates causal analysis inside `[Inference]` tags in Paragraph 2.
  > - **Editorial novelty gate:** The cron runs every 2 hours, but the agent can emit `SKIP` if no genuinely new high-significance global story has emerged, avoiding filler.
  > - **Boring, zero-cost stack:** One Python script (`agent.py`) runs in GitHub Actions, compiles a static archive (`site/index.html`, `archive-index.json`, 370+ static `/entry/<id>.html` pages, `feed.xml`, `rss.html`), and deploys to Cloudflare Pages. Optional weekly email signup uses Cloudflare Pages Functions + D1 + Resend.
  >
  > Curious what HN thinks about the signal-to-noise ratio, the 2019–2026 historical archive, and whether you'd prefer an RSS-first or daily-digest cadence.

### Day 4 — `r/InternetIsBeautiful`
- Check sidebar rules before posting (must be unique, interactive, free, non-paywalled, descriptive non-promo title).
- **Title:** `An interactive "exo-observer" archive that logs real Earth news from Dec 2019 to today as clinical orbital transmissions separated into verified facts and [Inference]`
- **Link:** `https://directive88.org`

### Day 6 — `r/worldbuilding` or `r/scifi` (Visual Hook)
- **Format:** 2-image gallery (`88.I.11.3` 2020 Pandemic `Card PNG` + today's live `Card PNG`).
- **Title:** `I built a live "Homeworld Directorate" orbital relay that logs real Earth history since Dec 2019 as clinical extraterrestrial field dossiers ("Primary Shell", "Synthetic Mirror", "Hardened Hive")`
- **First Comment:** Link to https://directive88.org + mention **Glossary & Protocol** and **Jump to COVID-19 (Dec 2019)**.

---

## Phase 2 (Days 8–14): Tech Communities, Indie Web & RSS Directories

### 1. Architecture Deep-Dive Posts (Days 8–11)
| Subreddit / Platform | Angle | Key Hook |
|---|---|---|
| **r/Python** (Showoff Saturday) | Technical breakdown | One Python file + GitHub Actions builds a 370-page global news archive, RSS feed, JSON search index, and weekly newsletter for $0/month |
| **r/Cloudflare** | Infrastructure showcase | Static Pages + D1 subscriber table + Pages Functions welcome/unsubscribe API + Resend custom relay subdomain |
| **r/rss** | Reader-first discovery | Zero-tracker world news wire with clean RSS 2.0 (`feed.xml`) + styled browser preview (`/rss.html`) from 29 global outlets |

### 2. Permanent Passive-Traffic Directories (Do Once)
- **Kagi Small Web** (https://github.com/kagisearch/smallweb)
- **ooh.directory** (https://ooh.directory)
- **Feedly / Inoreader** — open `https://directive88.org/feed.xml` once inside both so they index your feed in public search.
- **Indie Hackers** — short Day-7 builder log sharing traffic & subscriber conversion rate.

### 3. The 10-Minute Weekly Social Loop (X / Bluesky / Threads)
- **3–4x per week:** Download **`Card PNG`** + click **`Quote`** → post PNG + `[Inference]` quote + `/entry/<id>.html` permalink.
- **Every Sunday (18:30 UTC):** Post a 3-post mini-thread of the brand-new **Observer Internal Log**, linking to https://directive88.org.

---

## Phase 3 (Days 15–30): Compounding Retention & SEO
1. **Protect the Sunday Email Ritual:** Check Resend Deliverability Insights and open rates after the first two Sunday sends (target >40% open rate).
2. **Review Analytics Weekly:** Check Cloudflare Web Analytics (top referrers & landing pages) and Google Search Console Performance (impressions across `/entry/<id>.html`).
3. **Week 3 Tentpole Post:** Share a topic-shift breakdown from your **Planetary Telemetry** chart (*Public Health 2020 → Geopolitics & Inflation 2022 → AI & Resource Competition 2026*).

---

## Anti-Mistake Guardrails
- Never post to more than 1–2 subreddits in any 48-hour window (prevents domain spam filtering).
- Reply to **every** comment in the first 2 hours on Reddit and Show HN.
- Never argue with critics; thank them and log concrete improvements.
- Keep copy calm, curious, and understated — matching Directive 88-Alpha itself.

---

## 30-Day Scorecard

| Metric | Day 7 Target | Day 14 Target | Day 30 Target |
|---|---|---|---|
| **Unique Visitors (Cloudflare Analytics)** | 500–2,000 | 2,000–5,000 | 5,000–15,000 |
| **Active Email Subscribers (D1)** | 20–50 | 75–150 | 200–500+ |
| **Email Signup Conversion Rate** | >2% | >3% | >3.5% |
| **Google Indexed Pages (GSC)** | 10–50 | 100–250 | 350+ |
| **Weekly Retention (Sunday Email Open Rate)** | — | >45% | >40% |
