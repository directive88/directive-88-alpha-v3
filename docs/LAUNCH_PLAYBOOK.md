# Directive 88-Alpha: Organic Public Launch & Growth Playbook

> **Core Positioning:** Never pitch Directive 88-Alpha as an "AI news site" or "AI news aggregator." Pitch it as **an open-source, ad-free, static world-news archive built by one person to escape outrage-driven headlines**, where every entry links directly to primary international reporting and separates sourced facts from detached `[Inference]`.

---

## 1. Anti-"AI Slop" Launch Rules (Read Before Posting Anywhere)

The single biggest risk on Hacker News and Reddit is triggering people's "AI marketing" radar before they ever click the link. Follow these 7 rules on every post and comment:

1. **Write like a tired human builder, not a product marketer.** Short paragraphs, plain language, zero buzzwords ("revolutionary", "antidote", "curated intelligence", "game-changer"), zero emojis, and **zero em-dashes** in post copy.
2. **Never use AI engagement-bait closers.** Never end posts with *"Genuine question for feedback: what would you tweak?"* or *"Let me know your thoughts in the comments!"* Just explain what you built, what was tricky, and stop.
3. **Pre-empt the "AI slop" critique in the first 3 sentences.** Show your receipts immediately: 29 named global RSS feeds, a `SKIP:` novelty gate that refuses quiet cycles, a programmatic merged-story detector, Verified Signals on 100% of live and historical entries (317/317 historical milestones backfilled), and the exact prompt public in `observer_protocol.md`.
4. **Be 100% transparent about the 2019–2026 archive.** Never imply the live bot was running in 2019. State plainly that live 2-hour harvesting began in December 2026 and the December 2019–November 2026 baseline was compiled retrospectively as continuous context from COVID-19 onset, with verified public links on every record.
5. **Lead with engineering & craft, not the LLM.** People on HN, `r/Python`, `r/Cloudflare`, and IndieWeb love boring, resilient architecture: single-file Python stdlib static builder, zero trackers, ~\$0/month stack, RSS-first, strict CSP/HSTS, MIT licence.
6. **Show real records, not promotional landing copy.** Let a crisp `Card PNG` (e.g. `88.I.11.3` from March 2020 or a strong multi-source live intercept) speak for itself.
7. **Never cross-post rapidly.** Maximum 1–2 communities per 48-hour window. Rapid cross-posting triggers domain spam filters and burns goodwill.

---

## 2. Pre-Launch Readiness Check (Final 5 Minutes)

Already completed:
- [x] Temporary Resend key revoked (`Directive 88-Alpha Production Sending` active)
- [x] Weekly email dispatch verified end-to-end via GitHub Actions + Resend
- [x] 317/317 historical intercepts backfilled with 623 live-verified source links
- [x] Public `README.md`, MIT `LICENSE`, custom emblem + search-engine icons/JSON-LD live
- [x] GitHub security (Dependabot, Actions allowlist, `main` ruleset) and Cloudflare hardening (WAF rate limit, Full Strict TLS, DMARC/SPF, CSP/HSTS) live

Remaining quick checks before Day 1:
- [ ] **Wait for the first automated Sunday Observer Internal Log** (Sunday 18:00 UTC) so visitors see a live weekly synthesis cycle already completed, or launch Monday/Tuesday morning US East time right after it lands.
- [ ] **Verify Google Search Console (`Sitemaps`):** Confirm `https://directive88.org/sitemap.xml` shows `Success` and check that `/logo-512.png` and `/favicon-48x48.png` are crawlable.
- [ ] **Prepare 3 real visual assets (no mockups):**
  1. Download a `Card PNG` from a strong multi-source live intercept (e.g., `88.VII.50.6-01` or `88.VII.50.6-02`).
  2. Download a `Card PNG` from an iconic historical milestone (`88.I.11.3` March 2020 Pandemic declaration, or `88.II.12.1` Suez Canal).
  3. Take one clean desktop screenshot of https://directive88.org showing the header emblem, live intercept with Verified Signals, and Epoch timeline.

---

## 3. Phase 1 (Days 1–7): Core Organic Launch Wave

> **Timing Rule (AWST / UTC+8):** Target **US East Coast morning / Europe afternoon**: **13:00–14:30 UTC (9:00 PM – 10:30 PM AWST)**, ideally **Tuesday through Thursday** for Hacker News. Avoid Friday afternoons and weekends for Show HN.

### Day 1 (Monday night AWST) — Warm-Up on `r/SideProject`
Use this as a low-pressure shakedown to catch any edge-case UX feedback before Show HN.

- **Format:** Text post with your homepage screenshot or a single `Card PNG` attached.
- **Title:**
  > I built an open-source world news archive (2019-present) framed as orbital logs from a detached observer, with every post split into verified facts and `[Inference]`
- **Body:**
  > I got tired of outrage-baited news headlines, so I spent a few weeks building Directive 88-Alpha (https://directive88.org).
  >
  > The idea is simple: frame real world news as clinical field dossiers logged from high orbit above Earth, with a hard visual split between:
  >
  > 1. Sourced facts (Paragraph 1), naming the outlets directly and linking to clean source URLs underneath.
  > 2. `[Inference]` (Paragraph 2), isolating the causal read of strategic or economic incentives so opinion never bleeds into the reporting.
  >
  > Since "automated news site" usually means AI slop, I built a few strict guardrails and open-sourced the entire pipeline (MIT licence, including the exact prompt in `observer_protocol.md`):
  > - Pulls from 29 English international RSS feeds across Europe, Americas, Asia-Pacific, Middle East, Africa, markets, science, and climate.
  > - Picks at most one major global story per 2-hour cycle, with a `SKIP` novelty gate so quiet windows log nothing instead of filler.
  > - Rejects spliced two-story headlines programmatically and strips tracking params from every source link.
  > - Includes a curated Dec 2019 to Nov 2026 historical baseline (317 milestones, all backed by verified public links) alongside the live feed starting Dec 2026, plus a weekly Sunday synthesis log and RSS 2.0 feed.
  >
  > Stack is intentionally boring (~$0/mo): one Python script (`agent.py`) running on GitHub Actions that compiles static HTML + a client-side JSON index to Cloudflare Pages, with D1 + Resend for optional weekly emails and zero ads or trackers.
  >
  > Repo if you want to inspect the prompt or code: https://github.com/directive88/directive-88-alpha-v3

### Day 2 or 3 (Tuesday/Wednesday 13:00–14:30 UTC) — **Show HN** *(Highest-Leverage Traffic)*
- **URL:** `https://directive88.org`
- **Title:** `Show HN: Directive 88-Alpha, an open-source static world news archive (2019-present)`
- **First Comment (post within 60 seconds, dry builder tone):**
  > Hi HN. I built Directive 88-Alpha as a personal experiment in making daily world news less exhausting by stripping out sensational framing and separating sourced reporting from causal analysis.
  >
  > The conceit is an orbiting non-terrestrial observer ("Unit 11-Gamma") logging Earth events, which gives a natural excuse for a dry, clinical register. Since automated news projects are rightly viewed with scepticism here, I tried to engineer against the usual LLM failure modes and put everything in the open repo: https://github.com/directive88/directive-88-alpha-v3
  >
  > A few concrete things I ran into and fixed while building it:
  > - **Merged Franken-headlines:** Early runs kept combining two unrelated stories with "as" or "while" ("X happens as Y does Z"). Added a single-story prompt rule plus a deterministic regex check (`_detect_merged_story()` in `agent.py`) that rejects and retries spliced headlines.
  > - **Quiet-cycle filler:** The GitHub Actions cron runs every 2 hours, so without an exit hatch it padded slow windows with minor news. Added a `SKIP:` novelty gate that aborts the write when nothing genuinely significant broke.
  > - **Source verifiability:** Every live intercept pulls from 29 global RSS feeds and outputs cleaned source URLs (`Verified Signals`) right below Paragraph 1. The Dec 2019–Nov 2026 baseline (317 records) was compiled retrospectively as continuous context from COVID-19 onset, and every historical entry also links directly to verified reporting.
  > - **Prompt transparency:** The full system prompt is public at `observer_protocol.md`.
  > - **Static, ~$0/mo stack:** `agent.py` (Python 3.13, stdlib-only for offline `--render-only` builds) compiles `index.html`, `archive-index.json`, 380+ static `/entry/<id>.html` pages with `NewsArticle` JSON-LD, `feed.xml`, and `rss.html`, deployed on Cloudflare Pages. Optional weekly Sunday emails run on Pages Functions + D1 + Resend.
  >
  > Happy to answer questions on the prompt guardrails, RSS feed balance, or static architecture.

### Day 5 — `r/InternetIsBeautiful`
- Check sidebar rules first (must be interactive, free, non-paywalled, non-promotional title, no "I built").
- **Link:** `https://directive88.org`
- **Title:** `An ad-free, open-source world news archive from Dec 2019 to today logged as clinical orbital dossiers separating verified facts from [Inference]`

### Day 7 — Visual In-Universe Post on `r/worldbuilding` or `r/scifi`
Do **not** pitch it as a SaaS or news app. Share it as an in-universe artefact.
- **Format:** 2-image gallery (`88.I.11.3` March 2020 `Card PNG` + one strong current live `Card PNG`).
- **Title:** `Real Earth history (2019-2026) formatted as clinical orbital telemetry reports sent back to a Homeworld Directorate`
- **First Comment:** Briefly explain the real-world archive behind the in-universe terminology (`Primary Shell`, `Global Nervous System`, `Hardened Hive`) and link cleanly to https://directive88.org (checking sub self-promo rules first).

---

## 4. Phase 2 (Days 8–16): Small Web, RSS & Technical Communities *(Zero AI-Slop Stigma)*

These communities actively reward lightweight static HTML, RSS 2.0 feeds, zero trackers, and open-source craft. Most provide **permanent evergreen discovery** long after Reddit/HN spikes fade.

### 1. Permanent Indie Web & RSS Directories (Do Once — High Compounding ROI)
1. **Kagi Small Web** (https://github.com/kagisearch/smallweb) — open a PR adding `https://directive88.org/feed.xml` (meets their criteria: independent, ad-free, active RSS, non-commercial).
2. **Marginalia Search** (https://search.marginalia.nu) — submit `https://directive88.org` (specifically indexes independent, lightweight, non-bloated static sites).
3. **ooh.directory** (https://ooh.directory) — submit under News / World / Technology.
4. **Feedly, Inoreader, NewsBlur, Feedbin** — paste `https://directive88.org/feed.xml` into each reader once so the feed and its new `<image>` badge are indexed in public feed search.
5. **Discovery directories** — submit to **Cloudhiker** (https://cloudhiker.net) and **Discuvver** (https://www.discuvver.com) for steady curiosity traffic.
6. **Lobste.rs** (if you have an invite or know a member) — submit under `web` + `python` focusing on the zero-JS/static archive & RSS architecture.

### 2. Technical Breakdown Posts (Space 3–4 Days Apart)
| Community | When | Angle (No Marketing Tone) |
| --- | --- | --- |
| **`r/Python`** | Showoff Saturday | "Single-file Python static site builder + concurrent 29-feed RSS harvester that compiles 380+ SEO pages, JSON search index, and RSS 2.0 on GitHub Actions for ~$0/mo" (link to `agent.py` first, live site second) |
| **`r/Cloudflare`** | Weekday 13:00 UTC | "Zero-cost static archive + weekly newsletter on Cloudflare Pages, D1, Pages Functions, WAF rate limiting, and Resend relay" |
| **`r/rss`** | Weekday 13:00 UTC | "Clean RSS 2.0 world-news wire from 29 international outlets with zero trackers, stripped UTM params, and a styled browser preview at `/rss.html`" |

### 3. Bluesky + Mastodon (Fediverse) Organic Loop *(Better Link Reach Than X)*
Unlike X (which throttles external links), Bluesky and Mastodon users actively click indie web and RSS links.
- **Cadence:** 2–3 posts per week (never spam every 2-hour cycle).
- **Format:** Attach 1 `Card PNG` + 1 crisp sentence from the `[Inference]` paragraph + direct `/entry/<id>.html` permalink.
- **Style rule:** Zero "🧵 1/7" thread-bro hooks, zero "Check out my new project!", max 1–2 plain tags on Mastodon (`#worldnews #rss` or `#indieweb`), none needed on Bluesky.
- **Every Sunday (18:30 UTC):** Post the fresh weekly **Observer Internal Log** card + link to its permalink.

---

## 5. Phase 3 (Days 17–30): High-Ceiling Organic Tentpoles

Once the site has 2–3 weeks of clean live runs and weekly Internal Logs, deploy two high-ceiling content pieces that do not look like promotions at all:

### Tentpole A — `r/dataisbeautiful` `[OC]` Post (Week 3)
- Export a clean, high-resolution static chart from your **Planetary Telemetry** dataset (`site/archive-index.json`): *"How major global news topics shifted from 2020 to 2026 across 380+ logged world events (Public Health -> Inflation & Energy -> Geopolitics & AI)"*.
- Follow `r/dataisbeautiful` `[OC]` rules strictly: clean readable chart (no clutter), and in the mandatory top-level comment cite the data source (`site/archive-index.json` + methodology) and tools used (`Python` / `matplotlib` or `SVG`), linking casually to `directive88.org`.
- **Why it works:** `[OC]` visualisations earn thousands of organic views without triggering self-promotion scepticism.

### Tentpole B — Engineering Post-Mortem on Hacker News (Week 4)
- Write a concise, honest 800-word technical note (as a markdown page or GitHub doc / blog post): **"How I stopped my automated RSS news pipeline from generating AI slop"** covering the real bugs you hit and fixed:
  1. Spliced two-story headlines (`_detect_merged_story()`)
  2. Quiet-window padding (`SKIP:` novelty gate)
  3. Inline tag repetition (`_collapse_repeated_inference_tags()`)
  4. Resend silently failing via `Python-urllib` `403 (1010)` and empty GitHub Actions env vars
  5. Backfilling 623 verified links across 317 historical records without hallucinating URLs
- **Why it works:** HN regularly upvotes candid engineering war stories 3–5x higher than Show HN launches, and readers naturally click through to the site and subscribe.

### Tentpole C — Quiet Newsletter Cross-Swaps (Days 20–30)
- Reach out personally (short 3-sentence email, no template spam) to 3–5 small independent newsletters in geopolitics, calm/slow news, or hard sci-fi (500–5,000 subscribers) offering a mutual 1-line recommendation in Sunday's footer.

---

## 6. Comment-Section Playbook (Handling "Is This AI Slop?" Critics)

Reply to every substantive comment in the first 2 hours. Keep replies short, calm, and non-defensive.

| Objection | Calm, Disarming Reply |
| --- | --- |
| **"This is just AI slop / another LLM news wrapper."** | "Fair concern, most automated news sites are. That's specifically why I open-sourced `agent.py` and `observer_protocol.md`: it pulls from 29 named international RSS feeds, has a `SKIP` novelty gate so slow cycles log nothing, rejects spliced multi-story headlines, links every single claim to primary reporting directly below Paragraph 1, and isolates causal commentary inside `[Inference]` tags. Zero ads or SEO filler." |
| **"Why use an alien observer voice for real news?"** | "Modern headlines default to outrage and partisan framing. Putting a deliberately dry, clinical frame around real reporting strips out the emotional charge and makes the underlying incentives easier to read without doomscrolling." |
| **"How do I know the model isn't hallucinating facts?"** | "Every entry puts the corroborating outlet links (`Verified Signals`) right underneath Paragraph 1 so you can verify the original reporting in one click, and the prompt forbids introducing facts outside the fetched RSS items. If you spot a bad summary or weak source, the repo is MIT-licensed and open for issues." |
| **"Wait, was this really running since 2019?"** | "Good catch. The live 2-hour RSS harvester went live in December 2026. The Dec 2019 to Nov 2026 baseline was curated retrospectively so the archive starts cleanly at COVID-19 onset, and all 317 historical entries link directly to verified reporting and primary agency records. That provenance split is also noted in the site's Protocol modal." |

---

## 7. 30-Day Organic Scorecard

| Metric | Day 7 Target | Day 14 Target | Day 30 Target |
| --- | --- | --- | --- |
| **Unique Visitors (Cloudflare Analytics)** | 500–2,000 | 2,500–6,000 | 8,000–20,000 |
| **Active Email Subscribers (D1)** | 25–60 | 80–180 | 250–600+ |
| **RSS Subscribers (Feedly / Inoreader / Small Web)** | 15–40 | 50–120 | 150–400+ |
| **Email Signup Conversion Rate** | >2% | >3% | >3.5% |
| **Google Indexed Pages (GSC)** | 20–60 | 120–260 | 360+ |
| **Sunday Email Open Rate (Resend)** | — | >45% | >40% |
