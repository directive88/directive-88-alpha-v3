# Directive 88-Alpha: Quiet, Anti-Promotional Sharing Guide

> **Core Principle:** Never look like you are trying to acquire users, grow a newsletter, or market a product. Share Directive 88-Alpha the way an engineer or hobbyist shares a strange personal tool they built for themselves: plainly, briefly, admitting what is still rough, and giving full value inside the post even if the reader never clicks a link.

---

## 1. The Anti-Promotional & Anti-"AI Slop" Litmus Test

Before hitting Submit on anything, check every draft against these 8 rules:

1. **No feature lists or bolded bullet pitches.** Nothing screams "launch template" faster than 5 bolded selling points. Write 2 or 3 plain paragraphs like a normal human typing in a browser box.
2. **Always admit 1 or 2 real flaws or trade-offs.** Marketers never mention limitations. Mentioning that English-only feeds still lean Western, or that the prompt occasionally gets too bureaucratic, instantly signals honesty.
3. **Never ask for anything.** No *"Check it out!"*, no *"Subscribe if you like it!"*, no *"Genuine question: what would you tweak?"*, no *"Would love your feedback!"*. Just put the thing on the table and stop.
4. **Never link unprompted on non-promo communities.** On subs like `r/worldbuilding` or `r/scifi`, post the visual artefact with **no link at all**. Only drop the URL in a reply if someone genuinely asks where it's from.
5. **Zero marketing words or formatting tells.** No em-dashes, no emojis, no words like *"antidote"*, *"revolutionary"*, *"curated intelligence"*, *"game-changer"*, *"seamless"*, or *"sign up free"*.
6. **Value stands alone without clicking.** A chart, a bug fix, a funny/bleak historical dossier card, or a small code pattern should be interesting right there in the feed even if nobody visits `directive88.org`.
7. **Be upfront about the 2019-2026 baseline.** Always state casually that the live 2-hour harvester started in December 2026 and the 2019-2026 entries were compiled retrospectively from COVID-19 onset with verified links.
8. **Move slowly.** At most 1 post every 2 to 4 days. Participate normally in communities instead of dropping links and disappearing.

---

## 2. Pre-Sharing Readiness (5-Minute Check)

Already live:
- [x] Resend temporary key revoked; production sending key + weekly email dispatch verified
- [x] 341/341 historical intercepts backed by 763 verified links
- [x] Public `README.md`, MIT `LICENSE`, custom emblem + search-engine icons/JSON-LD live
- [x] GitHub security (Dependabot, Actions allowlist, `main` ruleset) and Cloudflare hardening (WAF rate limit, Full Strict TLS, DMARC/SPF, CSP/HSTS) active

Quick final checks:
- [ ] **Let the first automated Sunday Observer Internal Log run** (Sunday 18:00 UTC) so the site already has a real automated weekly log before anyone wanders in.
- [ ] **Check Google Search Console (`Sitemaps`):** Confirm `https://directive88.org/sitemap.xml` shows `Success`.
- [ ] **Save 2 clean `Card PNG` images + 1 plain screenshot:**
  - One strong multi-source live intercept (`88.VII.50.6-01` or `88.VII.50.6-02`).
  - One iconic 2020/2021 milestone (`88.I.11.3` March 2020 Pandemic or `88.II.12.2` Suez Canal).
  - One unedited desktop screenshot of https://directive88.org (no fake browser frames, no marketing callout arrows).

---

## 3. Phase 1 (Days 1–10): Quiet Initial Sharing

> **Best Time Window (AWST / UTC+8):** **13:00–14:30 UTC (9:00 PM – 10:30 PM AWST)**, Tuesday to Thursday for Hacker News.

### Step 1 (Day 1) — Low-Key Post on `r/SideProject`
Short, conversational, zero feature bullets, mentions real trade-offs.

- **Title:**
  > Made a small static news reader for myself that rewrites daily world headlines as dry orbital logs so I stop doomscrolling
- **Body:**
  > Normal news headlines have been wrecking my mood lately, so I threw together a personal static site (https://directive88.org) that logs world news in the voice of a bored orbital probe watching Earth.
  >
  > Every 2 hours a GitHub Action grabs 29 English international RSS feeds, picks at most one major story (or emits `SKIP` if nothing big happened), and splits it into two short paragraphs: plain sourced facts with cleaned outlet links underneath, then a separate `[Inference]` block for the strategic/economic incentives. I also backfilled a 2019-2026 baseline (341 events, all linked to real multi-source reporting) so I could search back to COVID onset.
  >
  > It's still rough in a few spots. English RSS feeds still tilt toward US/UK wire framing even with Asian and African outlets mixed in, and the model still occasionally slips into overly stiff phrasing that I'm tuning. Everything is just one Python file generating static HTML on Cloudflare Pages with zero ads or trackers, and the whole repo + system prompt is MIT-licensed on GitHub if anyone wants to poke at how I tried to stop it from turning into AI slop: https://github.com/directive88/directive-88-alpha-v3

### Step 2 (Day 3, Tue/Wed 13:00–14:30 UTC) — **Show HN**
Plain prose only. No bolded feature list, no pitch, honest about limitations, links straight to the code and prompt.

- **URL:** `https://directive88.org`
- **Title:** `Show HN: Directive 88-Alpha, a static world news archive written as orbital logs`
- **First Comment (post within 60 seconds):**
  > Hi HN. I built this mostly for my own morning read because I wanted world news without outrage framing, ads, or infinite feeds. It frames events as clinical dispatches from an orbiting observer and hard-splits each entry into sourced reporting (with cleaned links underneath) and a separate `[Inference]` paragraph.
  >
  > Because automated news sites usually turn into AI slop fast, most of the work was actually building guardrails against the LLM: a `SKIP:` novelty gate so quiet 2-hour cycles log nothing, a regex check (`_detect_merged_story`) to reject spliced "X happens as Y does Z" headlines, URL tracking-param stripping, and keeping the exact system prompt public (`observer_protocol.md`) so anyone can see what it is told to do.
  >
  > A couple of honest caveats: the live 2-hour RSS harvester only started in December 2026 (the Dec 2019 to Nov 2026 archive of 341 entries was curated retrospectively as continuous context, with verified public reporting links on each one), and because the 29 RSS feeds are English-only, coverage still skews somewhat Western despite including outlets from Asia, Europe, the Middle East, and Africa.
  >
  > The whole thing is one Python file (`agent.py`, stdlib-only for offline `--render-only` builds) running on GitHub Actions and pushing static HTML + a client-side JSON index + RSS 2.0 to Cloudflare Pages for ~$0/mo. Repo (MIT): https://github.com/directive88/directive-88-alpha-v3

### Step 3 (Day 6) — `r/worldbuilding` or `r/scifi` *(Zero-Link Artefact Post)*
Do **not** include a URL in the title, image caption, or top-level comment. Let people enjoy the artefact first; only share the URL if someone asks *"wait is this a real site?"*.

- **Format:** 2-image gallery (`88.I.11.3` March 2020 `Card PNG` + `88.II.12.2` Suez Canal `Card PNG`).
- **Title:** `Started logging real 2020-2026 Earth events as clinical orbital telemetry reports sent back to a Homeworld Directorate`
- **Caption (optional, 1 line):** `Trying to keep the tone dry and bureaucratic instead of melodramatic. Paragraph 1 is strictly real reporting, Paragraph 2 is the probe's detached read of why humans did it.`
- **If someone asks for a link in the comments:** Reply casually: `Yeah, I put the full archive up as a free static site here if you want to browse it: https://directive88.org`

### Step 4 (Day 9) — `r/InternetIsBeautiful`
Strictly follow their non-promotional rules (no "I built", purely descriptive).

- **Link:** `https://directive88.org`
- **Title:** `An ad-free static archive logging world news from Dec 2019 to today as clinical orbital dossiers split into sourced facts and [Inference]`

---

## 4. Phase 2 (Days 11–20): Quiet Small-Web, RSS & Builder Channels

These places reward restraint and technical substance, and bring steady organic readers for months without any hype.

### 1. Small Web & RSS Indexes (Submit Once, Forget About It)
1. **Kagi Small Web** (https://github.com/kagisearch/smallweb) — open a simple PR adding `https://directive88.org/feed.xml` (no pitch in the PR body, just follow their contributing format).
2. **Marginalia Search** (https://search.marginalia.nu) — submit `https://directive88.org`.
3. **ooh.directory** (https://ooh.directory) — submit under News / World.
4. **Feedly, Inoreader, NewsBlur, Feedbin** — subscribe to `https://directive88.org/feed.xml` once yourself so public feed search indexes it.
5. **Cloudhiker** (https://cloudhiker.net) & **Discuvver** (https://www.discuvver.com) — passive curiosity traffic.
6. **Lobste.rs** (only if you have an invite) — submit the GitHub repo or a technical writeup, never a product pitch.

### 2. Code-First Community Posts (Space 4+ Days Apart)
Put the **problem or code** first, and treat the live site as an afterthought:

| Community | Angle (Code/Utility First, Site Second) |
| --- | --- |
| **`r/Python`** (Showoff Saturday) | Link directly to `agent.py` or a short text breakdown of building a zero-dependency stdlib static site generator + concurrent RSS harvester in one file; mention `directive88.org` once at the end as the rendered output. |
| **`r/rss`** | Share the raw `https://directive88.org/feed.xml` (29 international feeds distilled to 1 major story per 2h, zero trackers, stripped UTM links) — no mention of the email newsletter or site features. |
| **`r/Cloudflare`** | Share the concrete lesson learned (e.g., how `Python-urllib` tripped Resend's Cloudflare `1010` 403 block, plus running a ~$0/mo static site + D1 + Pages Functions + Free WAF rate limit). |

### 3. Bluesky / Mastodon (Anti-Promo Cadence)
- **Rule of thumb:** Do **not** include a link on every post. Post 2 to 3 times a week; half the time just share a crisp `Card PNG` or a dry 2-sentence `[Inference]` excerpt with **no link at all**. Put the permalink in a quiet follow-up reply only on your strongest pieces or Sunday's weekly log.
- Zero hashtags on Bluesky; at most 1 plain tag on Mastodon (`#worldnews` or `#indieweb`). Zero "thread 1/6" hooks.

---

## 5. Phase 3 (Days 21–30): Standalone Artefacts That Travel on Their Own

The highest-reach organic posts never mention that you are "launching" anything.

### 1. `r/dataisbeautiful` `[OC]` Chart (Week 3)
- Build a clean, minimal chart from `site/archive-index.json` showing how major global news categories shifted across 2020–2026 (Public Health -> Inflation & Energy -> Geopolitics & AI).
- **Anti-promo rule:** Do **not** slap a big logo or website banner on the chart. Put a tiny muted footnote at the bottom (`Data: 380+ logged world events, 2020-2026`). In the mandatory `[OC]` comment, list your tool (`Python` / `matplotlib`) and link plainly to the open JSON dataset on GitHub (`site/archive-index.json`), mentioning the site only as where the dataset comes from.

### 2. Candid Engineering Post-Mortem on HN (Week 4)
- Publish a short, blunt technical note (on GitHub or a plain HTML page): **"Stopping an automated RSS pipeline from generating AI slop"** — walking through the actual ugly bugs you fixed:
  1. Why LLMs splice unrelated headlines with `"as"` and `"while"`, and the regex gate that caught it.
  2. Why a 2-hour cron produces filler without an explicit `SKIP:` exit hatch.
  3. Catching hallucinated/speculative historical entries and replacing them with 763 verified links.
  4. Getting silently bitten by GitHub Actions empty env vars (`EMAIL_FROM=""`) and Resend's Cloudflare `403 (1010)` block on `Python-urllib`.
- Keep the tone dry and self-deprecating. No call-to-action at the end.

---

## 6. Handling Sceptics in the Comments

Never argue, never sell, never sound defensive. Short, plain answers disarm cynicism immediately:

| Comment | Calm, Anti-Promo Reply |
| --- | --- |
| **"This is just AI slop."** | "Fair, most automated news sites are. I mostly built this to see if you could stop an LLM from doing the usual slop habits: 29 named RSS feeds, a `SKIP` gate so quiet windows log nothing, regex rejection of spliced headlines, verified links right under paragraph 1, and the full prompt open in `observer_protocol.md`. Still not perfect, happy to hear where it slips." |
| **"Why an alien persona?"** | "Mostly because normal headlines are exhausting. An overly dry, detached voice strips the emotional charge out of the news and makes the underlying incentives easier to read." |
| **"How do you stop hallucinations?"** | "Every entry puts the corroborating outlet links right below Paragraph 1 so you can verify the source in one click, and the prompt forbids adding facts outside the RSS items. If anything looks wrong, the repo is MIT and open for issues." |
| **"Was this really running in 2019?"** | "No, the live 2-hour harvester started in December 2026. The Dec 2019 to Nov 2026 entries were compiled retrospectively so the archive starts at COVID onset, with verified reporting links on all 341 records. That split is noted in the site's Protocol modal too." |

---

## 7. Simple Health Signals (Not Growth-Hacker KPIs)

Skip obsessing over conversion funnels. Just watch 4 quiet signals over the first month to see if real humans genuinely like it:
- **Repeat readers & direct traffic** in Cloudflare Web Analytics (people coming back on their own).
- **RSS & Sunday email retention** (Resend open rate staying above ~40% with very few unsubscribes).
- **Organic Google Search Console indexing** across `/entry/<id>` pages.
- **Unprompted shares or GitHub issues/PRs** from readers suggesting feeds or catching quirks.
