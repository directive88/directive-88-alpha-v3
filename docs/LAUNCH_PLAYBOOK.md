# Directive 88-Alpha: Quiet, Anti-Promotional Launch Playbook

> **Core Principle:** Never look like you are trying to acquire users, grow a newsletter, or market a product. Share Directive 88-Alpha the way an engineer or hobbyist shares a strange personal tool they built for themselves: plainly, briefly, admitting what is still rough, and giving full value inside the post even if the reader never clicks a link.

---

## 1. The Anti-Promotional & Anti-"AI Slop" Litmus Test

Before hitting Submit on anything, check every draft against these 8 rules:

1. **No feature lists or bolded bullet pitches.** Nothing screams "launch template" faster than 5 bolded selling points. Write 2 or 3 plain paragraphs like a normal human typing in a browser box.
2. **Always admit 1 or 2 real flaws or trade-offs.** Marketers never mention limitations. Mentioning that English-only feeds still lean Western, or that the prompt occasionally gets too stiff, instantly signals honesty.
3. **Never ask for anything.** No *"Check it out!"*, no *"Subscribe if you like it!"*, no *"Genuine question: what would you tweak?"*, no *"Would love your feedback!"*. Just put the thing on the table and stop.
4. **Never link unprompted on non-promo communities.** On subs like `r/worldbuilding` or `r/scifi`, post the visual artefact with **no link at all**. Only drop the URL in a reply if someone genuinely asks where it is from.
5. **Zero marketing words or formatting tells.** No em-dashes, no emojis, no words like *"antidote"*, *"revolutionary"*, *"curated intelligence"*, *"game-changer"*, *"seamless"*, or *"sign up free"*.
6. **Value stands alone without clicking.** A chart, a bug fix, a dry historical dossier card, or a small code pattern should be interesting right there in the feed even if nobody visits `directive88.org`.
7. **Be upfront about the 2019-2026 baseline.** Always state casually that the live 2-hour harvester started in December 2026 and the Dec 2019 to Nov 2026 entries were compiled retrospectively from COVID-19 onset with verified links.
8. **Move slowly.** At most 1 post every 2 to 4 days. Participate normally in communities instead of dropping links and disappearing.

---

## 2. Current Launch Readiness (Snapshot: December 2026)

Already live and verified:
- [x] **Archive scale & strict audit:** 484+ indexed records in `site/archive-index.json` (441 archived intercepts backed by 763+ verified links, rolling Last 24h front page, Daily Digests, 28 Internal Logs, and Founding Protocol entries), passing `python3 scripts/audit_archive.py --strict` with 0 errors.
- [x] **Front page, performance & mobile UX upgraded:** Plain-English lead pitch + accessible inline **How It Works** strip, **Clean Sans + Scanlines Off** default on the Phosphor palette, rolling **Last 24 Hours** front page, **Featured Directorate Briefing** showcase, lazy-loaded `archive-index.json` (zero 740 KB fetch on initial paint), `>=44px` mobile touch targets, and inline mobile Subscribe.
- [x] **Directorate Briefings & per-story OG cards live:** 28 long-form dossiers at `https://directive88.org/directorate` (scheduled monthly from 2027), plus pure-stdlib 1200x630 PNG Open Graph cards (`site/og/`) for all 28 Directorate dossiers and the latest 40 entries, `NewsArticle` `isBasedOn` source links, and native mobile `navigator.share`.
- [x] **Modular renderer & dual-cadence email hardened:** Site rendering extracted from `agent.py` into stdlib-only `site_builder/`; Resend + Cloudflare D1 now support **Weekly / Daily / Both** email choices (`docs/migrations/002_add_subscriber_cadence.sql`), instant tailored welcome emails, and RFC 8058 1-click unsubscribe.

---

## 3. Play-by-Play Public Rollout

> **Best Time Window (AWST / UTC+8):** **13:00 to 14:30 UTC (9:00 PM to 10:30 PM AWST)**, Tuesday to Thursday for Hacker News and major Reddit posts.
>
> **Epoch VIII (2027) Timing Hook:** Tech traffic on Hacker News and dev subreddits dips around Dec 24 to Jan 1. Run Plays 0 to 2 right away, then anchor **Play 3 (Show HN)** on **Tue Jan 5 / Wed Jan 6, 2027** right after the live automatic rollover from **Epoch VII (2026)** into **Epoch VIII (2027)** and the first monthly 2027 Directorate Briefing.

---

### Play 0 (Day 0, 20 Minutes): Pre-Flight Verification

Complete these quick checks before posting anywhere:
- [ ] **Apply D1 cadence migration (optional safety check):** `functions/api/subscribe.js` auto-adds `cadence` on first request, or run `docs/migrations/002_add_subscriber_cadence.sql` directly on `SUBSCRIBERS_DB` in Cloudflare D1 beforehand.
- [ ] **Incognito smoke test (desktop + mobile):** Open `https://directive88.org`, `https://directive88.org/directorate`, `https://directive88.org/entry/88.VII.51.6-02`, and `https://directive88.org/feed.xml`. Confirm Last 24h loads instantly without fetching `archive-index.json`, and verify mobile inline Subscribe + Share sheet.
- [ ] **Newsletter round-trip:** Subscribe once with a personal address testing Weekly/Daily/Both, confirm the Resend welcome email arrives cleanly, and test the 1-click unsubscribe link.
- [ ] **Social card preview check:** Paste a recent `/entry/<id>` URL and `/directorate/DIR-2026-Q4` into X/Bluesky/Discord/Slack previewers to confirm the custom 1200x630 PNG OG cards render sharply.
- [ ] **Google Search Console (and Bing Webmaster Tools):** Confirm `https://directive88.org/sitemap.xml` shows `Success` and `/entry/` + `/directorate/` pages are being indexed.
- [ ] **GitHub repo landing check:** Confirm the repo About section links to `https://directive88.org`, has clean topics (`world-news`, `rss`, `static-site-generator`, `cloudflare-pages`, `python`), and `README.md` reflects the current institutional voice and `/directorate` briefings.
- [ ] **Export 3 clean visual assets (no fake browser frames or marketing arrows):**
  - 1 unedited desktop screenshot of `https://directive88.org`.
  - 1 strong recent multi-source live intercept `Card PNG` (or generated `site/og/entry/*.png`).
  - 1 iconic historical milestone `Card PNG` (`88.I.11.3` March 2020 Pandemic or `88.II.12.2` Suez Canal).

---

### Play 1 (Day 1): Set-and-Forget RSS & Small-Web Discovery

Zero risk, zero hype, and steady organic discovery for months:

1. **Major RSS Readers:** Subscribe to `https://directive88.org/feed.xml` yourself in **Feedly**, **Inoreader**, **NewsBlur**, and **Feedbin** so their public feed search directories index it immediately.
2. **Kagi Small Web:** Open a minimal PR at `https://github.com/kagisearch/smallweb` adding `https://directive88.org/feed.xml` (follow their contributing format strictly, no pitch in the PR body).
3. **Marginalia Search:** Submit `https://directive88.org` at `https://search.marginalia.nu`.
4. **ooh.directory:** Submit `https://directive88.org` under News / World at `https://ooh.directory`.
5. **Passive curiosity indexes:** Submit to **Cloudhiker** (`https://cloudhiker.net`) and **Discuvver** (`https://www.discuvver.com`).
6. **Lobste.rs (only if you have an invite):** Submit the GitHub repo or a technical engineering note, never a product launch post.

---

### Play 2 (Day 2): Soft Launch & Feedback Test on `r/SideProject`

Low stakes. Use the comments to see what strangers question or misunderstand before going to Hacker News.

- **Title:**
  > Made a small static news reader for myself that logs daily world headlines in a dry orbital format so I stop doomscrolling
- **Body:**
  > Normal news headlines have been wrecking my mood lately, so I threw together a personal static site (https://directive88.org) that logs world news in a flat, clinical reporting format.
  >
  > Every 2 hours a GitHub Action grabs 29 English international RSS feeds, picks at most one major story (or emits `SKIP` if nothing significant happened), and splits it into two short paragraphs: plain sourced facts with cleaned outlet links underneath, then a separate `[Inference]` block looking at the strategic or economic incentives. It also compiles daily digests, weekly Sunday summaries (both available by email or RSS), and longer Directorate briefings (`/directorate`), plus a backfilled 2019-2026 baseline so I can search back to COVID onset.
  >
  > It is still rough in a few spots. English RSS feeds still tilt toward US/UK wire framing even with Asian, European, Middle Eastern, and African outlets mixed in, and the model still occasionally slips into overly stiff phrasing that I am tuning. Everything is Python stdlib static HTML + pure-stdlib PNG OG cards on Cloudflare Pages with zero ads or trackers, and the repo + system prompt + audit script are MIT-licensed on GitHub if anyone wants to poke at how I tried to stop it from turning into AI slop: https://github.com/directive88/directive-88-alpha-v3

---

### Play 3 (Tue Jan 5 / Wed Jan 6, 2027, 13:00-14:30 UTC): Show HN

Plain prose only. Lead with the anti-slop engineering guardrails, anchor to the fresh **Epoch VIII (2027)** rollover, disclose the retrospective baseline up front, and stay online for 2 hours to answer questions calmly.

- **URL:** `https://directive88.org`
- **Title:** `Show HN: Directive 88-Alpha, a static world news archive written as orbital logs`
- **First Comment (post within 60 seconds):**
  > Hi HN. I built this mostly for my own morning read because I wanted world news without outrage framing, ads, or infinite feeds. It leads with a rolling last-24-hours briefing and hard-splits each entry into sourced reporting (with cleaned links underneath) and a separate `[Inference]` paragraph written in plain institutional English.
  >
  > Because automated news sites turn into AI slop fast, most of the work was building guardrails against the LLM: a `SKIP:` novelty gate so quiet 2-hour cycles log nothing, a regex check (`_detect_merged_story`) to reject spliced "X happens as Y does Z" headlines, URL tracking-param stripping, a strict CI audit script (`scripts/audit_archive.py --strict`) enforcing source diversity and voice hygiene, and keeping the exact system prompt public (`observer_protocol.md`) so anyone can inspect what it is told to do.
  >
  > A couple of honest caveats: the live 2-hour RSS harvester started in December 2026 (the Dec 2019 to Nov 2026 archive and 28 quarterly `/directorate` briefings were compiled retrospectively as continuous context, with 763+ verified public reporting links; live monthly Directorate dossiers and Epoch VIII began in January 2027), and because the 29 RSS feeds are English-only, coverage still skews somewhat Western despite including outlets from Asia, Europe, the Middle East, and Africa.
  >
  > Everything runs with Python stdlib for offline `--render-only` builds (`agent.py` + `site_builder/`, including pure-stdlib PNG OG cards and a lazy-loaded client search index) on GitHub Actions + Cloudflare Pages + D1 for ~$0/mo. Repo (MIT): https://github.com/directive88/directive-88-alpha-v3

---

### Play 4 (Days 6 to 12, Spaced 3-4 Days Apart): Visual & Curiosity Waves

#### 4A. `r/worldbuilding` or `r/scifi` *(Zero-Link Artefact Post)*
Do **not** include a URL in the title, image caption, or top-level comment. Let people enjoy the artefact first; only share the URL if someone asks *"wait is this a real site?"*.

- **Format:** 2-image gallery (`88.I.11.3` March 2020 `Card PNG` + `88.II.12.2` Suez Canal `Card PNG`).
- **Title:** `Started logging real 2020-2026 Earth events as clinical orbital telemetry reports with zero sci-fi melodrama`
- **Caption (optional, 1 line):** `Trying to keep the tone flat and institutional instead of dramatic. Paragraph 1 is strictly real reporting, Paragraph 2 is a detached read of the underlying incentives.`
- **If someone asks for a link in the comments:** Reply casually: `Yeah, I put the full archive up as a free static site here if you want to browse it: https://directive88.org`

#### 4B. `r/InternetIsBeautiful` (3 to 4 Days Later)
Strictly follow their non-promotional rules (no "I built", purely descriptive).

- **Link:** `https://directive88.org`
- **Title:** `An ad-free static archive logging world news from Dec 2019 to today as clinical dossiers split into sourced facts and [Inference]`

---

### Play 5 (Days 14 to 21, Spaced 4+ Days Apart): Code-First & RSS Channels

Put the **problem, feed, or code** first, and treat the live site as an afterthought:

| Community | Angle (Utility/Code First, Site Second) |
| --- | --- |
| **`r/rss`** | Share the raw `https://directive88.org/feed.xml` (29 international feeds distilled to at most 1 major story per 2h, zero trackers, stripped UTM links). No mention of the email newsletter or site features. |
| **`r/Python`** (Showoff Saturday) | Link directly to `agent.py` or a short text breakdown of building a single-file stdlib static site generator + concurrent RSS harvester + strict archive audit gate; mention `directive88.org` once at the end as the rendered output. |
| **`r/Cloudflare`** | Share the concrete technical breakdown (running a ~$0/mo static archive on Pages + D1 + Pages Functions + Free WAF rate limit, plus the gotcha of `Python-urllib` tripping Resend's Cloudflare `1010` 403 block). |

**Bluesky / Mastodon (Quiet Ongoing Cadence):**
- Post 2 to 3 times a week. Half the time share just a crisp `Card PNG` or a dry 2-sentence `[Inference]` excerpt with **no link at all**.
- Put the permalink quietly in a follow-up reply only on your strongest pieces, Sunday's Internal Log, or the monthly `/directorate` briefing.
- Zero hashtags on Bluesky; at most 1 plain tag on Mastodon (`#worldnews` or `#indieweb`). Zero "thread 1/6" hooks.

---

### Play 6 (Days 21 to 30): Standalone Artefacts That Travel on Their Own

The highest-reach organic posts never mention that you are "launching" anything.

#### 6A. `r/dataisbeautiful` `[OC]` Chart (Week 3)
- Build a clean, minimal chart from `site/archive-index.json` showing how major global news categories shifted across 2020 to 2026 (Public Health -> Inflation & Energy -> Geopolitics & AI).
- **Anti-promo rule:** Do **not** slap a big logo or website banner on the chart. Put a tiny muted footnote at the bottom (`Data: 470+ logged world events, 2020-2026`). In the mandatory `[OC]` comment, list your tool (`Python` / `matplotlib`) and link plainly to the open JSON dataset on GitHub (`site/archive-index.json`), mentioning the site only as where the dataset comes from.

#### 6B. Candid Engineering Post-Mortem on HN (Week 4)
- Publish a short, blunt technical note (on GitHub or a plain HTML page): **"Stopping an automated RSS pipeline from generating AI slop"** walking through the real bugs you fixed:
  1. Why LLMs splice unrelated headlines with `"as"` and `"while"`, and the regex gate that caught it.
  2. Why a 2-hour cron produces filler without an explicit `SKIP:` exit hatch.
  3. Catching speculative historical entries, verifying 763 links, and enforcing source diversity (`<=35%` per domain/epoch) in CI via `scripts/audit_archive.py --strict`.
  4. Scrubbing sci-fi lore jargon into plain institutional prose so the tone stays readable long-term.
  5. Getting silently bitten by GitHub Actions empty env vars (`EMAIL_FROM=""`) and Resend's Cloudflare `403 (1010)` block on `Python-urllib`.
- Keep the tone dry and self-deprecating. No call-to-action at the end.

---

## 4. Handling Sceptics in the Comments

Never argue, never sell, never sound defensive. Short, plain answers disarm cynicism immediately:

| Comment | Calm, Anti-Promo Reply |
| --- | --- |
| **"This is just AI slop."** | "Fair, most automated news sites are. I mostly built this to see if you could stop an LLM from doing the usual slop habits: 29 named RSS feeds, a `SKIP` gate so quiet windows log nothing, regex rejection of spliced headlines, verified links right under paragraph 1, a strict CI audit script, and the full prompt open in `observer_protocol.md`. Still not perfect, happy to hear where it slips." |
| **"Why this clinical orbital framing?"** | "Mostly because normal headlines are exhausting. A flat, institutional voice strips the emotional charge out of the news and makes the underlying incentives easier to read." |
| **"How do you stop hallucinations?"** | "Every entry puts the corroborating outlet links right below Paragraph 1 so you can verify the source in one click, the prompt forbids adding facts outside the RSS items, and `scripts/audit_archive.py --strict` checks links, dates, and source diversity on every build. If anything looks wrong, the repo is MIT and open for issues." |
| **"Was this really running in 2019?"** | "No, the live 2-hour harvester started in December 2026. The Dec 2019 to Nov 2026 entries were compiled retrospectively so the archive starts at COVID onset, with 763 verified reporting links across the 341 historical records. That split is noted in the site's Protocol Guide too." |

---

## 5. Simple Health Signals (Not Growth-Hacker KPIs)

Skip obsessing over conversion funnels. Watch 4 quiet signals over the first month to see if real humans genuinely like it:
- **Repeat readers & direct traffic** in Cloudflare Web Analytics (people coming back on their own).
- **RSS & Sunday email retention** (Resend open rate staying above ~40% with very few unsubscribes).
- **Organic Google Search Console indexing** across `/entry/<id>` and `/directorate/<id>` pages.
- **Unprompted shares or GitHub issues/PRs** from readers suggesting feeds or catching quirks.
