#!/usr/bin/env python3
"""Directive 88-Alpha: Exo-Observer automated field intercept and static archive generator."""

from __future__ import annotations

import argparse
import concurrent.futures
import html
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from email.utils import format_datetime
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape as xml_escape

BASE_DIR = Path(__file__).resolve().parent
PROTOCOL_PATH = BASE_DIR / "observer_protocol.md"
STATE_PATH = BASE_DIR / "state.json"
LOGS_DIR = BASE_DIR / "src" / "content" / "logs"
INTERNAL_LOGS_DIR = BASE_DIR / "src" / "content" / "internal_logs"
DIGESTS_DIR = BASE_DIR / "src" / "content" / "digests"
DIRECTORATE_DIR = BASE_DIR / "src" / "content" / "directorate"
HISTORICAL_DIR = BASE_DIR / "src" / "content" / "historical"
SITE_DIR = BASE_DIR / "site"
ENTRY_DIR = SITE_DIR / "entry"
INDEX_PATH = SITE_DIR / "index.html"
ARCHIVE_INDEX_PATH = SITE_DIR / "archive-index.json"
DIRECTORATE_INDEX_PATH = SITE_DIR / "directorate-index.json"
DIRECTORATE_PAGE_PATH = SITE_DIR / "directorate.html"
DIRECTORATE_PAGES_DIR = SITE_DIR / "directorate"
FEED_PATH = SITE_DIR / "feed.xml"
RSS_PAGE_PATH = SITE_DIR / "rss.html"
SITEMAP_PATH = SITE_DIR / "sitemap.xml"
ROBOTS_PATH = SITE_DIR / "robots.txt"
NOT_FOUND_PATH = SITE_DIR / "404.html"
HEADERS_PATH = SITE_DIR / "_headers"
REDIRECTS_PATH = SITE_DIR / "_redirects"
LEGACY_REDIRECTS_PATH = BASE_DIR / "src" / "content" / "legacy_redirects.json"
ENV_PATH = BASE_DIR / ".env"

SITE_URL = "https://directive88.org"
# Consolidated Gemini synthesis config (env-overridable; swap Helium <-> Hydrogen in one line).
# Synthesis passes pair gemini-helium and gemini-4-hydrogen rather than silently falling back to Flash-Lite.
PRIMARY_MODEL = os.environ.get("GEMINI_PRIMARY_MODEL", "gemini-helium")
FALLBACK_MODEL = os.environ.get("GEMINI_FALLBACK_MODEL", "gemini-4-hydrogen")
THINKING_LEVEL: str = (
    os.environ.get("GEMINI_THINKING_LEVEL", "MEDIUM").strip().upper() or "MEDIUM"
)
# Models supporting explicit ThinkingConfig(thinking_level=...). Note: gemini-4-* rejects MINIMAL.
THINKING_LEVEL_MODELS: frozenset[str] = frozenset(
    {
        "gemini-helium",
        "gemini-4-hydrogen",
        "gemini-4-neon",
        "gemini-3.8-flash",
        "gemini-3.5-flash-lite",
    }
)
NO_MINIMAL_THINKING_PREFIXES: tuple[str, ...] = ("gemini-4-",)
FEED_TIMEOUT_SECONDS = 15
MAX_FEED_BYTES = 2 * 1024 * 1024
FETCH_ALL_FEEDS_TIMEOUT_SECONDS = 45
# Allow 120s read timeout for medium/high thinking passes.
GEMINI_TIMEOUT_MS = int(os.environ.get("GEMINI_TIMEOUT_MS", "120000"))
ENTRIES_PER_FEED = 4
MAX_RECENT_INTERCEPTS = 36
MAX_RECENT_URLS = 120
INTERNAL_LOG_SUNDAY_HOUR_UTC = 18
DAILY_DIGEST_HOUR_UTC = 22
DAILY_DIGEST_MIN_INTERCEPTS = 3

USER_AGENT = (
    "Directive-88-Alpha-Exo-Observer/1.0 "
    "(+https://directive88.org; Orbital Telemetry Harvester)"
)

FEEDS: list[tuple[str, str]] = [
    # Global & Multilateral
    ("UN News", "https://news.un.org/feed/subscribe/en/news/all/rss.xml"),
    ("WHO News", "https://www.who.int/rss-feeds/news-english.xml"),
    # Europe & UK
    ("BBC World", "https://feeds.bbci.co.uk/news/world/rss.xml"),
    ("The Guardian World", "https://www.theguardian.com/world/rss"),
    ("Deutsche Welle (DW)", "https://rss.dw.com/rdf/rss-en-top"),
    ("France 24", "https://www.france24.com/en/rss"),
    ("Euronews", "https://www.euronews.com/rss?format=mrss&level=theme&name=news"),
    ("Sky News World", "https://feeds.skynews.com/feeds/rss/world.xml"),
    ("Politico Europe", "https://www.politico.eu/feed/"),
    # Americas
    ("New York Times World", "https://rss.nytimes.com/services/xml/rss/nyt/World.xml"),
    ("Washington Post World", "https://feeds.washingtonpost.com/rss/world"),
    ("NPR World", "https://feeds.npr.org/1004/rss.xml"),
    ("PBS NewsHour World", "https://www.pbs.org/newshour/feeds/rss/world"),
    # Asia-Pacific
    ("Channel News Asia (CNA)", "https://www.channelnewsasia.com/api/v1/rss-outbound-feed?_format=xml"),
    ("ABC News Australia", "https://www.abc.net.au/news/feed/51120/rss.xml"),
    ("South China Morning Post", "https://www.scmp.com/rss/91/feed"),
    ("The Hindu International", "https://www.thehindu.com/news/international/feeder/default.rss"),
    ("Straits Times World", "https://www.straitstimes.com/news/world/rss.xml"),
    ("Japan Times", "https://www.japantimes.co.jp/feed/"),
    # Middle East & Africa
    ("Al Jazeera English", "https://www.aljazeera.com/xml/rss/all.xml"),
    ("Africanews", "https://www.africanews.com/feed/"),
    # Markets, Energy & Climate
    ("Financial Times World", "https://www.ft.com/world?format=rss"),
    ("CNBC World Markets", "https://www.cnbc.com/id/100727362/device/rss/rss.html"),
    ("Carbon Brief", "https://www.carbonbrief.org/feed/"),
    # Science, Tech & Space
    ("Nature", "https://www.nature.com/nature.rss"),
    ("NASA", "https://www.nasa.gov/feed/"),
    ("ScienceDaily Top News", "https://www.sciencedaily.com/rss/top.xml"),
    ("Ars Technica", "https://feeds.arstechnica.com/arstechnica/index"),
    ("MIT Technology Review", "https://www.technologyreview.com/feed/"),
]


def load_local_env(env_path: Path) -> None:
    """Load key=value pairs from a local .env file without overriding existing environment variables."""
    if not env_path.is_file():
        return
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


def load_protocol(path: Path) -> str:
    """Read observer_protocol.md."""
    return path.read_text(encoding="utf-8").strip()


def load_state(path: Path) -> dict[str, Any]:
    """Read state.json."""
    with path.open("r", encoding="utf-8") as fh:
        data = json.load(fh)
    if "recent_intercepts" not in data or not isinstance(data["recent_intercepts"], list):
        data["recent_intercepts"] = []
    if "recent_urls" not in data or not isinstance(data["recent_urls"], list):
        data["recent_urls"] = []
    if "last_internal_log_week" not in data:
        data["last_internal_log_week"] = None
    if "last_daily_digest_date" not in data:
        data["last_daily_digest_date"] = None
    return data


def save_state(path: Path, state: dict[str, Any]) -> None:
    """Persist state.json with formatted indentation."""
    path.write_text(json.dumps(state, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def strip_html(raw: str) -> str:
    """Remove HTML tags and collapse whitespace in feed summaries."""
    cleaned = re.sub(r"<[^>]+>", " ", raw or "")
    cleaned = html.unescape(cleaned)
    return re.sub(r"\s+", " ", cleaned).strip()


def _fetch_single_feed(item: tuple[str, str]) -> list[dict[str, str]]:
    """Fetch and parse one RSS/RDF/Atom feed."""
    import feedparser

    source_name, url = item
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "application/rss+xml, application/atom+xml, application/rdf+xml, application/xml, text/xml;q=0.9, */*;q=0.8",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=FEED_TIMEOUT_SECONDS) as response:
            raw_bytes = response.read(MAX_FEED_BYTES)
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        print(f"[WARN] Feed fetch failed for {source_name} ({url}): {exc}", file=sys.stderr)
        return []

    try:
        parsed = feedparser.parse(raw_bytes)
    except Exception as exc:
        print(f"[WARN] Feed parse failed for {source_name} ({url}): {exc}", file=sys.stderr)
        return []

    entries = getattr(parsed, "entries", []) or []
    if not entries:
        print(f"[WARN] No entries returned for {source_name} ({url})", file=sys.stderr)
        return []

    feed_signals: list[dict[str, str]] = []
    for entry in entries[:ENTRIES_PER_FEED]:
        title = strip_html(str(entry.get("title", "")))
        link = clean_signal_url(str(entry.get("link", "")).strip())
        summary = strip_html(str(entry.get("summary", entry.get("description", ""))))
        if len(summary) > 200:
            summary = summary[:197].rstrip() + "..."
        published = str(entry.get("published", entry.get("updated", ""))).strip()
        if title and link:
            feed_signals.append(
                {
                    "source": source_name,
                    "title": title,
                    "link": link,
                    "published": published,
                    "summary": summary,
                }
            )
    return feed_signals


def fetch_signals() -> list[dict[str, str]]:
    """Fetch the latest entries from all configured RSS/RDF/Atom feeds concurrently."""
    signals: list[dict[str, str]] = []
    executor = concurrent.futures.ThreadPoolExecutor(max_workers=10)
    futures = {executor.submit(_fetch_single_feed, item): item[0] for item in FEEDS}
    try:
        done, not_done = concurrent.futures.wait(
            futures.keys(),
            timeout=FETCH_ALL_FEEDS_TIMEOUT_SECONDS,
        )
        for fut in done:
            source_name = futures[fut]
            try:
                signals.extend(fut.result())
            except Exception as exc:
                print(f"[WARN] Feed worker failed for {source_name}: {exc}", file=sys.stderr)
        if not_done:
            slow_names = sorted(futures[fut] for fut in not_done)
            print(
                f"[WARN] Feed harvest timed out after {FETCH_ALL_FEEDS_TIMEOUT_SECONDS}s; "
                f"skipped {len(slow_names)} slow feed(s): {', '.join(slow_names)}",
                file=sys.stderr,
            )
    finally:
        executor.shutdown(wait=False, cancel_futures=True)
    return signals


def build_prompt(signals: list[dict[str, str]], state: dict[str, Any], utc_now: datetime) -> str:
    """Construct the user prompt with live feed signals and headline-only dedupe history."""
    seen_urls = set(state.get("recent_urls", []))
    fresh_signals = [sig for sig in signals if sig.get("link") not in seen_urls]
    active_signals = fresh_signals if len(fresh_signals) >= 4 else signals

    recent_lines: list[str] = []
    for item in state.get("recent_intercepts", [])[-24:]:
        ts = item.get("timestamp", "unknown")
        full_text = str(item.get("full_text", ""))
        hl_match = re.search(r"(?im)^Headline:\s*(.+)$", full_text)
        label = hl_match.group(1).strip() if hl_match else str(item.get("summary", "")).strip()
        if label:
            recent_lines.append(f"- [{ts}] {label}")
    recent_block = "\n".join(recent_lines) if recent_lines else "None recorded yet."

    signal_lines: list[str] = []
    for idx, sig in enumerate(active_signals, start=1):
        entry_str = (
            f"{idx}. [{sig['source']}] {sig['title']} | URL: {sig['link']}"
        )
        if sig["published"]:
            entry_str += f" | Published: {sig['published']}"
        if sig["summary"]:
            entry_str += f" | Note: {sig['summary']}"
        signal_lines.append(entry_str)
    signals_block = "\n".join(signal_lines)

    return f"""Task Instructions:
1. Novelty Gate (Strict): First check whether a genuinely high-significance global development exists in the Incoming Raw Planetary Signals that has NOT already been covered in Recent Intercepts Already Logged. Strongly prefer events corroborated by 2+ international outlets (or unmistakable landmark scientific, economic, climate, or spaceflight developments). If only minor updates, routine commentary, local/sports/celebrity items, or already-covered angles remain, output strictly `SKIP: <brief 5-12 word reason>` and nothing else so the archive stays high-signal (roughly 3 to 6 entries per day).
2. Otherwise, select strictly ONE story: the single most consequential world-news development not yet logged. NEVER merge two unrelated stories, regions, or domains into one intercept. Vary regions and domains naturally across successive runs.
3. Output Line 1 as `Headline: <concise 5-12 word objective world-news headline focused exclusively on this single event>`, followed by a blank line. Deliberately vary your headline cadence, length, and grammatical opener from the last 4 entries in Recent Intercepts Already Logged instead of defaulting every time to `<Country> <Verb> <Object> Amid <Noun>`: rotate naturally among actor-verb leads, outcome- or figure-first leads (e.g. `Two-Billion-Euro EU Fine Hits ...`), colon-framed topic tags (e.g. `UN Deadlock: Security Council Splits on ...`), crisp 5-7 word short leads, and event- or subject-first forms. Prefer crisp `US` or `UK` where natural instead of repeating `United States` / `United Kingdom`, avoid overusing `Amid`, and NEVER splice two separate events with "as", "while", or "and" (for example, never write "<Event A> as <Unrelated Event B>").
4. Write a Field Intercept strictly between 110 and 160 words total across the two paragraphs combined (excluding the Headline line and Verified Signals list), structured in exactly two tight paragraphs with NO callsign or greeting preamble:
   - Paragraph 1: Must stand completely on its own without assuming the reader read the Headline. Open with a concrete factual sentence stating who did what and where, explicitly naming the corroborating source outlets (2 to 4 distinct outlets when multiple feeds report the same event). Stay strictly on this ONE event: NEVER use pivot words such as "Separately,", "Simultaneously,", "Concurrently,", "Meanwhile,", "Elsewhere,", or "In separate developments,". Write strictly in plain institutional English: NEVER use sci-fi lore terms (such as "bipeds", "Primary Shell", "Synthetic Mirror", "Digital Cave", "Kinetic Stall", "Global Nervous System", "Agentic Delegate", or "Hardened Hive") or first-person narrator commentary.
   - Paragraph 2: Begin ONCE with `[Inference] ` (do NOT repeat `[Inference]` on later sentences in the same paragraph). Write 2 crisp, concrete sentences in plain institutional English (no sci-fi lore terms, no first-person pronouns) diagnosing the specific strategic, economic, or institutional mechanism behind this event (name real levers like tariffs, debt yields, coalition votes, energy chokepoints, or grid capacity). NEVER use vague abstract filler or boilerplate such as "protracted institutional friction", "systemic exposure", "cascading disruption", "the highest-likelihood explanation is", "weighs competing strategic incentives", or "highlights ongoing friction".
5. After a blank line, conclude with a plain-text block starting on its own line with `Verified Signals:` followed by one bullet line per cited source in the format `- Outlet Name: https://exact-url-from-input`. Every URL in Verified Signals MUST report on this SAME single event.
6. Output plain text only (no markdown headings, no callsign preamble, no markdown bolding, no code fences, no emojis, and no em-dashes or en-dashes). Write strictly in Australian English.

Current Orbital Telemetry Context:
- UTC Timestamp: {utc_now.strftime('%Y-%m-%dT%H:%M:%SZ')}
- Current Epoch: {state.get('current_epoch', 'Unknown')}
- Current Quarter: {state.get('current_quarter', 'Unknown')}

Recent Intercepts Already Logged (DO NOT repeat these stories or topics):
{recent_block}

Incoming Raw Planetary Signals:
{signals_block}
"""


def _collapse_repeated_inference_tags(text: str) -> str:
    """Keep a single leading [Inference] tag per inference paragraph for cleaner reading."""
    blocks = re.split(r"(\n\s*\n)", text)
    out: list[str] = []
    for block in blocks:
        stripped = block.strip()
        if stripped.startswith("[Inference]"):
            rest = stripped[len("[Inference]") :].strip()
            rest = re.sub(r"\s*\[Inference\]\s*", " ", rest).strip()
            out.append(f"[Inference] {rest}")
        else:
            out.append(block)
    return "".join(out)


_AU_WORD_MAP: tuple[tuple[str, str, bool], ...] = (
    # (us_pattern, au_replacement, lowercase_only)
    ("analyze", "analyse", False),
    ("analyzed", "analysed", False),
    ("analyzes", "analyses", False),
    ("analyzing", "analysing", False),
    ("polarize", "polarise", False),
    ("polarized", "polarised", False),
    ("polarizes", "polarises", False),
    ("polarizing", "polarising", False),
    ("polarization", "polarisation", False),
    ("stabilize", "stabilise", False),
    ("stabilized", "stabilised", False),
    ("stabilizes", "stabilises", False),
    ("stabilizing", "stabilising", False),
    ("stabilization", "stabilisation", False),
    ("destabilize", "destabilise", False),
    ("destabilized", "destabilised", False),
    ("destabilizes", "destabilises", False),
    ("destabilizing", "destabilising", False),
    ("destabilization", "destabilisation", False),
    ("prioritize", "prioritise", False),
    ("prioritized", "prioritised", False),
    ("prioritizes", "prioritises", False),
    ("prioritizing", "prioritising", False),
    ("prioritization", "prioritisation", False),
    ("synthesize", "synthesise", False),
    ("synthesized", "synthesised", False),
    ("synthesizes", "synthesises", False),
    ("synthesizing", "synthesising", False),
    ("modernize", "modernise", False),
    ("modernized", "modernised", False),
    ("modernizes", "modernises", False),
    ("modernizing", "modernising", False),
    ("modernization", "modernisation", False),
    ("militarize", "militarise", False),
    ("militarized", "militarised", False),
    ("militarizes", "militarises", False),
    ("militarizing", "militarising", False),
    ("militarization", "militarisation", False),
    ("mobilize", "mobilise", False),
    ("mobilized", "mobilised", False),
    ("mobilizes", "mobilises", False),
    ("mobilizing", "mobilising", False),
    ("mobilization", "mobilisation", False),
    ("weaponize", "weaponise", False),
    ("weaponized", "weaponised", False),
    ("weaponizes", "weaponises", False),
    ("weaponizing", "weaponising", False),
    ("weaponization", "weaponisation", False),
    ("centralize", "centralise", False),
    ("centralized", "centralised", False),
    ("centralizing", "centralising", False),
    ("centralization", "centralisation", False),
    ("decentralize", "decentralise", False),
    ("decentralized", "decentralised", False),
    ("decentralizing", "decentralising", False),
    ("decentralization", "decentralisation", False),
    ("subsidize", "subsidise", False),
    ("subsidized", "subsidised", False),
    ("subsidizes", "subsidises", False),
    ("subsidizing", "subsidising", False),
    ("utilize", "utilise", False),
    ("utilized", "utilised", False),
    ("utilizes", "utilises", False),
    ("utilizing", "utilising", False),
    ("utilization", "utilisation", False),
    ("recognize", "recognise", False),
    ("recognized", "recognised", False),
    ("recognizes", "recognises", False),
    ("recognizing", "recognising", False),
    ("criticize", "criticise", False),
    ("criticized", "criticised", False),
    ("criticizes", "criticises", False),
    ("criticizing", "criticising", False),
    ("normalize", "normalise", False),
    ("normalized", "normalised", False),
    ("normalizes", "normalises", False),
    ("normalizing", "normalising", False),
    ("normalization", "normalisation", False),
    ("digitize", "digitise", False),
    ("digitized", "digitised", False),
    ("digitizes", "digitises", False),
    ("digitizing", "digitising", False),
    ("digitization", "digitisation", False),
    ("digitalize", "digitalise", False),
    ("digitalized", "digitalised", False),
    ("digitalizing", "digitalising", False),
    ("digitalization", "digitalisation", False),
    ("authorize", "authorise", False),
    ("authorized", "authorised", False),
    ("authorizes", "authorises", False),
    ("authorizing", "authorising", False),
    ("authorization", "authorisation", False),
    ("minimize", "minimise", False),
    ("minimized", "minimised", False),
    ("minimizes", "minimises", False),
    ("minimizing", "minimising", False),
    ("maximize", "maximise", False),
    ("maximized", "maximised", False),
    ("maximizes", "maximises", False),
    ("maximizing", "maximising", False),
    ("neutralize", "neutralise", False),
    ("neutralized", "neutralised", False),
    ("neutralizes", "neutralises", False),
    ("neutralizing", "neutralising", False),
    ("monetize", "monetise", False),
    ("monetized", "monetised", False),
    ("monetizing", "monetising", False),
    ("monetization", "monetisation", False),
    ("jeopardize", "jeopardise", False),
    ("jeopardized", "jeopardised", False),
    ("jeopardizes", "jeopardises", False),
    ("jeopardizing", "jeopardising", False),
    ("penalize", "penalise", False),
    ("penalized", "penalised", False),
    ("penalizes", "penalises", False),
    ("penalizing", "penalising", False),
    ("standardize", "standardise", False),
    ("standardized", "standardised", False),
    ("standardizing", "standardising", False),
    ("standardization", "standardisation", False),
    ("localize", "localise", False),
    ("localized", "localised", False),
    ("localizing", "localising", False),
    ("localization", "localisation", False),
    ("globalize", "globalise", False),
    ("globalized", "globalised", False),
    ("globalizing", "globalising", False),
    ("globalization", "globalisation", False),
    ("civilization", "civilisation", False),
    ("civilizations", "civilisations", False),
    ("maneuver", "manoeuvre", False),
    ("maneuvers", "manoeuvres", False),
    ("maneuvered", "manoeuvred", False),
    ("maneuvering", "manoeuvring", False),
    ("behavior", "behaviour", False),
    ("behaviors", "behaviours", False),
    ("behavioral", "behavioural", False),
    ("traveled", "travelled", False),
    ("traveling", "travelling", False),
    ("traveler", "traveller", False),
    ("travelers", "travellers", False),
    ("canceled", "cancelled", False),
    ("canceling", "cancelling", False),
    ("fueled", "fuelled", False),
    ("fueling", "fuelling", False),
    ("signaled", "signalled", False),
    ("signaling", "signalling", False),
    ("modeled", "modelled", False),
    ("modeling", "modelling", False),
    ("labeled", "labelled", False),
    ("labeling", "labelling", False),
    # Lowercase-only entries protect official proper nouns (e.g. World Health Organization,
    # Department of Defense, Australian Labor Party, Pearl Harbor, Kennedy Center).
    ("organization", "organisation", True),
    ("organizations", "organisations", True),
    ("defense", "defence", True),
    ("defenses", "defences", True),
    ("offense", "offence", True),
    ("offenses", "offences", True),
    ("center", "centre", True),
    ("centers", "centres", True),
    ("centered", "centred", True),
    ("centering", "centring", True),
    ("labor", "labour", True),
    ("labors", "labours", True),
    ("color", "colour", True),
    ("colors", "colours", True),
    ("colored", "coloured", True),
    ("favor", "favour", True),
    ("favors", "favours", True),
    ("favored", "favoured", True),
    ("favorable", "favourable", True),
    ("harbor", "harbour", True),
    ("harbors", "harbours", True),
    ("neighbor", "neighbour", True),
    ("neighbors", "neighbours", True),
    ("neighboring", "neighbouring", True),
    ("rumor", "rumour", True),
    ("rumors", "rumours", True),
    ("skeptic", "sceptic", True),
    ("skeptics", "sceptics", True),
    ("skeptical", "sceptical", True),
    ("skepticism", "scepticism", True),
)

_AU_ANYCASE_LOOKUP = {us: au for us, au, lc_only in _AU_WORD_MAP if not lc_only}
_AU_LOWER_LOOKUP = {us: au for us, au, lc_only in _AU_WORD_MAP if lc_only}
_AU_ANYCASE_RE = re.compile(
    r"\b(" + "|".join(sorted(_AU_ANYCASE_LOOKUP.keys(), key=len, reverse=True)) + r")\b",
    flags=re.IGNORECASE,
)
_AU_LOWER_RE = re.compile(
    r"\b(" + "|".join(sorted(_AU_LOWER_LOOKUP.keys(), key=len, reverse=True)) + r")\b",
)


def _match_case(original: str, replacement: str) -> str:
    if original.isupper():
        return replacement.upper()
    if original[:1].isupper():
        return replacement[:1].upper() + replacement[1:]
    return replacement


def _normalise_au_english(text: str) -> str:
    """Convert common US spellings to Australian English in prose while skipping URLs and proper nouns."""
    parts = re.split(r"(?im)^(?=Verified Signals\s*:)", text, maxsplit=1)
    prose = parts[0]
    tail = parts[1] if len(parts) > 1 else ""

    def _replace_segment(seg: str) -> str:
        seg = _AU_ANYCASE_RE.sub(
            lambda m: _match_case(m.group(0), _AU_ANYCASE_LOOKUP[m.group(0).lower()]),
            seg,
        )
        seg = _AU_LOWER_RE.sub(lambda m: _AU_LOWER_LOOKUP[m.group(0)], seg)
        return seg

    # Protect any inline URLs inside prose from spelling substitution
    tokens = re.split(r"(https?://[^\s<>)\]]+)", prose)
    normalised_prose = "".join(
        tok if tok.startswith(("http://", "https://")) else _replace_segment(tok)
        for tok in tokens
    )
    return normalised_prose + tail


def sanitise_output(text: str) -> str:
    """Enforce formatting hygiene, strip code fences/preambles, clean URLs, and normalise dashes."""
    cleaned = text.strip()
    cleaned = re.sub(r"^```[a-zA-Z]*\s*", "", cleaned)
    cleaned = re.sub(r"\s*```$", "", cleaned)
    cleaned = cleaned.replace("\u2014", " - ").replace("\u2013", "-")
    # Strip accidental Observer callsign preamble sentences on body paragraphs
    cleaned = re.sub(
        r"(?im)^(?:Observer Unit 11-Gamma (?:logs|notes|records|observes|reports)[^.\n]*\.\s*)+",
        "",
        cleaned,
    )
    cleaned = re.sub(r"(?im)^Field Intercept\s*:\s*", "", cleaned)
    # Strip RSS tracking parameters from any Verified Signals URLs before persisting
    cleaned = re.sub(
        r"(https?://[^\s<>)\]]+)",
        lambda m: clean_signal_url(m.group(1)),
        cleaned,
    )
    cleaned = _collapse_repeated_inference_tags(cleaned)
    cleaned = _normalise_au_english(cleaned)
    cleaned = re.sub(r" {2,}", " ", cleaned)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    return cleaned.strip()


def parse_skip_response(text: str) -> str | None:
    """Return skip reason if the model triggered the editorial novelty gate ('SKIP: ...')."""
    first_line = (text.strip().splitlines() or [""])[0].strip()
    m = re.match(r"^SKIP\b[:\-\s]*(.*)$", first_line, flags=re.IGNORECASE)
    if m:
        return m.group(1).strip() or "No novel high-significance global signal available."
    return None


def _detect_merged_story(text: str) -> str | None:
    """Detect whether a generated Field Intercept spliced two stories or omitted sourced facts in P1."""
    body_only = re.split(r"(?im)^Verified Signals\s*:", text, maxsplit=1)[0].strip()
    hl_match = re.search(r"(?im)^Headline:\s*(.+)$", body_only)
    headline = hl_match.group(1).strip() if hl_match else ""
    body_without_hl = re.sub(r"(?im)^Headline:\s*.+\n+", "", body_only, count=1).strip()
    paras = [p.strip() for p in re.split(r"\n\s*\n", body_without_hl) if p.strip()]
    p1 = paras[0] if paras else ""

    # 1. Explicit multi-story transition cues in Paragraph 1
    if re.search(
        r"(?i)\b(?:separately,|simultaneously,|concurrently,|in separate developments|in another development|meanwhile,\s+(?:in|according|reports|[A-Z])|elsewhere,)",
        p1,
    ):
        return "Paragraph 1 contains an unrelated multi-story transition marker."

    # 2. Two-clause headline spliced with 'while <Subject ...>' (excluding 'while <verbing>')
    if re.search(r"(?i)\bwhile\s+(?!\w+ing\b)[A-Za-z][A-Za-z0-9'-]*(?:\s+[A-Za-z0-9'-]+){2,}", headline):
        return f"Headline appears to splice two clauses with 'while': {headline}"

    # 3. Two-clause headline spliced with 'as <Second Event Clause>'
    # Allow legitimate grammatical 'as' (e.g. 'swears in X as new prime minister', 'confirmed as hottest year')
    as_match = re.search(r"(?i)^(.+?)\s+as\s+(.+)$", headline)
    if as_match:
        left_side = as_match.group(1).strip()
        right_side = as_match.group(2).strip()
        right_words = right_side.split()
        role_prefix = re.match(
            r"(?i)^(?:a|an|the|new|first|hottest|coldest|top|key|chief|prime|acting|interim|sole|next|former|official)\b",
            right_side,
        )
        role_verb = re.search(
            r"(?i)\b(?:swears?\s+in|sworn\s+in|elected|named|appointed|confirmed|chosen|selected|takes?\s+office|serves?|acts?|emerges?|hailed|known|seen|viewed|regarded)\b",
            left_side,
        )
        if len(right_words) >= 4 and not role_prefix and not role_verb:
            return f"Headline appears to splice two events with 'as': {headline}"

    # 4. Guard against weak fallback Paragraph 1 that skips naming any cited outlet
    if p1 and not p1.startswith("[Inference]"):
        sig_split = re.split(r"(?im)^Verified Signals\s*:", text, maxsplit=1)
        if len(sig_split) == 2:
            outlets = [
                re.sub(r"\s*\([^)]*\)\s*", "", m.group(1)).strip()
                for m in re.finditer(r"(?m)^[-*•]\s*([^:\n]+?)\s*:\s*https?://", sig_split[1])
            ]
            if outlets and not any(
                (o.lower() in p1.lower() or o.split()[0].lower() in p1.lower())
                for o in outlets
                if len(o) >= 2
            ):
                return "Paragraph 1 does not name any corroborating outlet from Verified Signals."

    return None


def _resolve_thinking_level(model_name: str, thinking_level: str | None) -> str | None:
    """Return a valid thinking_level for model_name (coercing MINIMAL -> LOW on gemini-4-*)."""
    if not thinking_level or model_name not in THINKING_LEVEL_MODELS:
        return None
    level = thinking_level.strip().upper()
    if level == "MINIMAL" and model_name.startswith(NO_MINIMAL_THINKING_PREFIXES):
        print(
            f"[WARN] Model {model_name} does not support thinking_level=MINIMAL; using LOW.",
            file=sys.stderr,
        )
        return "LOW"
    return level


def _build_generate_config(
    types_mod: Any,
    model_name: str,
    protocol: str,
    *,
    thinking_level: str | None = THINKING_LEVEL,
) -> tuple[Any, str | None]:
    """Construct a Gemini 4 / Helium compatible GenerateContentConfig (no sampling params)."""
    # Omit max_output_tokens so models keep their full 64K default for combined thinking + output.
    kwargs: dict[str, Any] = {
        "system_instruction": protocol,
    }
    resolved_level = _resolve_thinking_level(model_name, thinking_level)
    if resolved_level:
        kwargs["thinking_config"] = types_mod.ThinkingConfig(thinking_level=resolved_level)
    return types_mod.GenerateContentConfig(**kwargs), resolved_level


def _build_model_attempts_plan() -> list[tuple[str, int, int]]:
    """Build a deduplicated synthesis failover chain of (model_id, max_attempts, base_backoff_s)."""
    candidates = (
        (PRIMARY_MODEL, 3, 8),
        (FALLBACK_MODEL, 3, 8),
    )
    plan: list[tuple[str, int, int]] = []
    seen: set[str] = set()
    for model_name, max_attempts, backoff_seconds in candidates:
        name = (model_name or "").strip()
        if name and name not in seen:
            seen.add(name)
            plan.append((name, max_attempts, backoff_seconds))
    return plan


def _is_transient_model_error(exc: Exception) -> bool:
    """Return True only for transient errors; fail over immediately on 4xx/daily-quota errors."""
    if isinstance(exc, (TimeoutError, ConnectionError)):
        return True

    msg = str(exc).lower()
    status_code = getattr(exc, "code", None) or getattr(exc, "status_code", None)

    if isinstance(status_code, int) and status_code in {400, 401, 403, 404}:
        return False

    non_transient_markers = (
        "400 ",
        "401 ",
        "403 ",
        "404 ",
        "invalid_argument",
        "permission_denied",
        "not_found",
        "unauthenticated",
        "failed_precondition",
        "api_key_invalid",
        "paid plan",
        "upgrade your plan",
        "limit: 0",
        "per day",
        "perday",
        "daily limit",
    )
    if any(marker in msg for marker in non_transient_markers):
        return False

    if isinstance(status_code, int) and status_code in (429, 500, 503, 504, 529):
        return True

    return any(
        tok in msg
        for tok in (
            "529",
            "504",
            "503",
            "500",
            "429",
            "unavailable",
            "resource_exhausted",
            "overloaded",
            "high demand",
            "timeout",
            "timed out",
            "deadline",
            "empty response",
            "internal",
            "connection",
            "reset",
        )
    )


def _describe_empty_response(response: Any) -> str:
    """Extract finish_reason / prompt_feedback diagnostics when a Gemini response has no text."""
    bits: list[str] = []
    try:
        pf = getattr(response, "prompt_feedback", None)
        if pf is not None:
            br = getattr(pf, "block_reason", None)
            if br:
                bits.append(f"block_reason={br}")
        cands = getattr(response, "candidates", None) or []
        if cands:
            fr = getattr(cands[0], "finish_reason", None)
            if fr:
                bits.append(f"finish_reason={fr}")
        else:
            bits.append("candidates=0")
    except Exception:
        pass
    return f" ({', '.join(bits)})" if bits else ""


def generate_intercept(
    protocol: str,
    prompt: str,
    *,
    enforce_single_story: bool = False,
    thinking_level: str | None = THINKING_LEVEL,
) -> tuple[str, str]:
    """Call Gemini API with exponential backoff, optional single-story validation, and fallback."""
    from google import genai
    from google.genai import types

    if not (os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")):
        raise RuntimeError(
            "GEMINI_API_KEY is not set in the environment. "
            "Export GEMINI_API_KEY or place it in a local .env file before running agent.py."
        )

    client = genai.Client(http_options=types.HttpOptions(timeout=GEMINI_TIMEOUT_MS))

    last_error: Exception | None = None
    attempts_plan = _build_model_attempts_plan()
    for idx, (model_name, max_attempts, backoff_seconds) in enumerate(attempts_plan):
        config, resolved_level = _build_generate_config(
            types,
            model_name,
            protocol,
            thinking_level=thinking_level,
        )
        level_tag = resolved_level or "default"
        for attempt in range(1, max_attempts + 1):
            try:
                suffix = f" (retry {attempt}/{max_attempts})" if attempt > 1 else ""
                print(
                    f"[INFO] Invoking Gemini model={model_name} thinking_level={level_tag}{suffix}"
                )
                response = client.models.generate_content(
                    model=model_name,
                    contents=prompt,
                    config=config,
                )
                try:
                    text = (response.text or "").strip()
                except Exception:
                    text = ""
                if not text:
                    diag = _describe_empty_response(response)
                    raise RuntimeError(f"Model {model_name} returned an empty response{diag}.")
                cleaned = sanitise_output(text)
                if enforce_single_story and not parse_skip_response(cleaned):
                    merge_reason = _detect_merged_story(cleaned)
                    if merge_reason:
                        print(
                            f"[WARN] Single-story guardrail triggered ({merge_reason}); "
                            f"requesting focused single-event rewrite...",
                            file=sys.stderr,
                        )
                        rewrite_prompt = (
                            f"{prompt}\n\n"
                            f"CORRECTION REQUIRED:\n"
                            f"Your previous draft violated the single-story rule ({merge_reason}):\n"
                            f"---\n{cleaned}\n---\n"
                            f"Discard the secondary story completely. Rewrite the Headline, Paragraph 1, "
                            f"Paragraph 2, and Verified Signals strictly about the SINGLE highest-significance "
                            f"global event only. Do not use 'as' or 'while' to join two events in the headline, "
                            f"and do not use 'Separately', 'Simultaneously', 'Concurrently', or 'Meanwhile'."
                        )
                        try:
                            fix_resp = client.models.generate_content(
                                model=model_name,
                                contents=rewrite_prompt,
                                config=config,
                            )
                            fix_text = (fix_resp.text or "").strip()
                            if fix_text:
                                cleaned = sanitise_output(fix_text)
                        except Exception as fix_exc:
                            print(
                                f"[WARN] Single-story rewrite failed ({fix_exc}); keeping initial output.",
                                file=sys.stderr,
                            )
                print(
                    f"[INFO] Synthesis complete: model={model_name} thinking_level={level_tag}"
                )
                return cleaned, model_name
            except Exception as exc:
                last_error = exc
                print(
                    f"[WARN] Model {model_name} (thinking_level={level_tag}) failed: {exc}",
                    file=sys.stderr,
                )
                if attempt < max_attempts and _is_transient_model_error(exc):
                    wait_s = backoff_seconds * (2 ** (attempt - 1))
                    print(
                        f"[INFO] Transient error on {model_name}; waiting {wait_s}s before retry...",
                        file=sys.stderr,
                    )
                    time.sleep(wait_s)
                    continue
                break
        if idx + 1 < len(attempts_plan):
            next_model = attempts_plan[idx + 1][0]
            print(
                f"[WARN] Falling back from {model_name} to {next_model} "
                f"(trigger: {type(last_error).__name__}: {last_error})",
                file=sys.stderr,
            )

    raise RuntimeError(f"All Gemini models failed. Last error: {last_error}") from last_error


def extract_summary(full_text: str) -> str:
    """Derive a concise one-line summary from the first substantive empirical paragraph."""
    paragraphs = [
        re.sub(r"\s+", " ", block).strip()
        for block in re.split(r"\n\s*\n", full_text.strip())
        if block.strip()
    ]
    chosen = ""
    for para in paragraphs:
        lower = para.lower()
        if lower.startswith("verified signals:") or lower.startswith("headline:") or para.startswith("[Inference]"):
            continue
        if lower.startswith("observer unit 11-gamma") and len(para) < 120:
            continue
        chosen = para
        break
    if not chosen and paragraphs:
        chosen = paragraphs[0]
    if len(chosen) <= 220:
        return chosen
    sentence_match = re.match(r"^(.{40,220}?[.!?])(?:\s|$)", chosen)
    if sentence_match:
        return sentence_match.group(1)
    return chosen[:217].rstrip() + "..."


def append_markdown_log(
    logs_dir: Path,
    utc_now: datetime,
    state: dict[str, Any],
    intercept_text: str,
    model_used: str,
) -> Path:
    """Append the new intercept to src/content/logs/YYYY-MM-DD.md with YAML frontmatter."""
    logs_dir.mkdir(parents=True, exist_ok=True)
    date_str = utc_now.strftime("%Y-%m-%d")
    timestamp_str = utc_now.strftime("%Y-%m-%dT%H:%M:%SZ")
    log_path = logs_dir / f"{date_str}.md"

    epoch = str(state.get("current_epoch", "")).replace('"', '\\"')
    quarter = str(state.get("current_quarter", "")).replace('"', '\\"')

    entry_block = (
        f"\n## Intercept {timestamp_str}\n\n"
        f"<!-- model: {model_used} -->\n\n"
        f"{intercept_text}\n"
    )

    if not log_path.exists():
        frontmatter = (
            "---\n"
            f'title: "Directive 88-Alpha Field Dossier: {date_str}"\n'
            f'pubDate: "{date_str}"\n'
            f'epoch: "{epoch}"\n'
            f'quarter: "{quarter}"\n'
            "---\n"
        )
        log_path.write_text(frontmatter + entry_block, encoding="utf-8")
    else:
        with log_path.open("a", encoding="utf-8") as fh:
            fh.write("\n---\n" + entry_block)

    return log_path


TRACKING_QUERY_PARAMS: set[str] = {
    "at_medium",
    "at_campaign",
    "traffic_source",
    "maca",
    "ocid",
    "ref",
    "fbclid",
    "gclid",
    "mc_cid",
    "mc_eid",
}


def clean_signal_url(raw_url: str) -> str:
    """Remove RSS/campaign tracking query parameters while keeping functional article URLs intact."""
    url = raw_url.strip().rstrip(".,);")
    try:
        parsed = urllib.parse.urlsplit(url)
        if not parsed.query:
            return url
        kept = [
            (k, v)
            for k, v in urllib.parse.parse_qsl(parsed.query, keep_blank_values=True)
            if not k.lower().startswith("utm_") and k.lower() not in TRACKING_QUERY_PARAMS
        ]
        new_query = urllib.parse.urlencode(kept)
        return urllib.parse.urlunsplit((parsed.scheme, parsed.netloc, parsed.path, new_query, parsed.fragment))
    except Exception:
        return url


def render_signals_heading(count: int) -> str:
    """Render the VERIFIED SIGNALS header with a 4-bar corroboration signal-strength meter."""
    n = max(1, int(count))
    bars_on = min(4, n)
    if n >= 4:
        label = f"High Corroboration ({n})"
    elif n == 3:
        label = "Multi-Source (3)"
    elif n == 2:
        label = "Corroborated (2)"
    else:
        label = "Single Signal (1)"
    bars_html = "".join('<i class="on"></i>' if i < bars_on else "<i></i>" for i in range(4))
    return (
        '<div class="signals-heading">'
        '<span>VERIFIED SIGNALS</span>'
        f'<span class="signal-meter" title="Corroboration strength: {n} linked source{"s" if n != 1 else ""}">'
        f'<span class="sig-bars" aria-hidden="true">{bars_html}</span>'
        f'<span class="sig-label">{html.escape(label)}</span>'
        '</span></div>'
    )


def display_signal_url(raw_url: str) -> str:
    """Format a signal URL concisely as 'domain.com/path...' without scheme or ugly tracking junk."""
    cleaned = clean_signal_url(raw_url)
    try:
        parsed = urllib.parse.urlsplit(cleaned)
        host = parsed.netloc.lower()
        if host.startswith("www."):
            host = host[4:]
        path = parsed.path.rstrip("/")
        label = f"{host}{path}" if path else host
        if len(label) > 68:
            label = label[:65].rstrip("/-") + "..."
        return label or cleaned
    except Exception:
        return cleaned


# Legacy sci-fi nickname tooltips retired under plain institutional English protocol.
GLOSSARY_TOOLTIP_RULES: list[tuple[re.Pattern[str], str]] = []


def _render_segment_with_tooltips(raw_segment: str) -> str:
    """Safely escape text and wrap non-overlapping taxonomy phrases in hover tooltip spans."""
    spans: list[tuple[int, int, str, str]] = []
    for pattern, definition in GLOSSARY_TOOLTIP_RULES:
        for m in pattern.finditer(raw_segment):
            start, end = m.start(), m.end()
            if not any(start < s[1] and end > s[0] for s in spans):
                spans.append((start, end, m.group(0), definition))
    if not spans:
        return html.escape(raw_segment)
    spans.sort(key=lambda s: s[0])
    out: list[str] = []
    cursor = 0
    for start, end, matched_text, definition in spans:
        if start > cursor:
            out.append(html.escape(raw_segment[cursor:start]))
        out.append(
            f'<span class="tax-term" tabindex="0" data-def="{html.escape(definition, quote=True)}">'
            f"{html.escape(matched_text)}</span>"
        )
        cursor = end
    if cursor < len(raw_segment):
        out.append(html.escape(raw_segment[cursor:]))
    return "".join(out)


def format_intercept_body_html(full_text: str, enable_tooltips: bool = False) -> str:
    """Safely render an intercept's paragraphs and Verified Signals list into escaped HTML."""
    blocks = [b.strip() for b in re.split(r"\n\s*\n", full_text.strip()) if b.strip()]
    parts: list[str] = []

    for block in blocks:
        lines = [ln.strip() for ln in block.splitlines() if ln.strip()]
        if lines and lines[0].lower().startswith("headline:"):
            if len(lines) == 1:
                continue
            lines = lines[1:]
        if lines and lines[0].lower().startswith("verified signals:"):
            parts.append('<div class="signals-block">')
            parts.append('<div class="signals-heading">VERIFIED SIGNALS</div>')
            parts.append('<ul class="signals-list">')
            signal_lines = lines[1:]
            remainder = lines[0][len("verified signals:") :].strip()
            if remainder:
                signal_lines.insert(0, remainder)
            for sig_line in signal_lines:
                item = re.sub(r"^[-*•]\s*", "", sig_line)
                url_match = re.search(r"(https?://[^\s<>]+)", item)
                if url_match:
                    url = clean_signal_url(url_match.group(1))
                    label = item[: url_match.start()].strip().rstrip(":").strip()
                    safe_url = html.escape(url, quote=True)
                    safe_label = html.escape(label or display_signal_url(url))
                    safe_disp = html.escape(display_signal_url(url))
                    parts.append(
                        f'<li><span class="sig-outlet">{safe_label}</span>: '
                        f'<a href="{safe_url}" target="_blank" rel="noopener noreferrer">{safe_disp}</a></li>'
                    )
                else:
                    parts.append(f"<li>{html.escape(item)}</li>")
            parts.append("</ul>")
            parts.append("</div>")
        else:
            joined = " ".join(lines)
            is_inference_para = joined.startswith("[Inference]")
            if is_inference_para:
                rest = joined[len("[Inference]") :].strip()
                rest = re.sub(r"\s*\[Inference\]\s*", " ", rest).strip()
                joined = f"[Inference] {rest}"
            if enable_tooltips:
                highlighted = "".join(
                    '<span class="inference-tag">[Inference]</span>'
                    if part == "[Inference]"
                    else _render_segment_with_tooltips(part)
                    for part in re.split(r"(\[Inference\])", joined)
                )
            else:
                escaped = html.escape(joined)
                highlighted = escaped.replace(
                    "[Inference]",
                    '<span class="inference-tag">[Inference]</span>',
                )
            cls = "intercept-para inference-para" if is_inference_para else "intercept-para"
            parts.append(f'<p class="{cls}">{highlighted}</p>')

    return "\n".join(parts)


TOPIC_RULES: list[tuple[str, re.Pattern[str]]] = [
    (
        "Geopolitics & Conflict",
        re.compile(
            r"\b(war|invasion|missile|airstrike|drone|military|nato|sanction|ceasefire|diplomat|election|parliament|congress|coup|border|ukraine|russia|gaza|israel|iran|taiwan|china|syria|sudan|houthi|hezbollah|un general assembly|sovereign|martial law|insurrection|capitol)\b",
            re.IGNORECASE,
        ),
    ),
    (
        "Economy & Markets",
        re.compile(
            r"\b(inflation|market|bank|reserve|interest-rate|tariff|trade|economy|economic|recession|stock|bitcoin|crypto|ipo|valuation|gdp|debt|imf|world bank|layoff|workforce|strike|labour|shipping|canal|oil|crude|opec|brent|supply chain)\b",
            re.IGNORECASE,
        ),
    ),
    (
        "AI & Tech",
        re.compile(
            r"\b(ai\b|artificial intelligence|agentic|gpt|openai|chatgpt|algorithm|cyber|ransomware|software|data centre|data center|vision pro|meta\b|twitter|tiktok|internet|subsea cable|5g|superconductor|digital|synthetic intelligence|machine-to-machine|hacking|deep-fake)\b",
            re.IGNORECASE,
        ),
    ),
    (
        "Science & Space",
        re.compile(
            r"\b(nasa|artemis|mars|lunar|moon|orbital|spacex|starship|webb|jwst|exoplanet|comet|fusion|ignition|radar|satellite|solar storm|cme|eclipse|superconductor|science|scientific|nature)\b",
            re.IGNORECASE,
        ),
    ),
    (
        "Climate & Energy",
        re.compile(
            r"\b(climate|temperature|heatwave|wildfire|flood|hurricane|drought|el nino|glacier|cop2|cop3|fossil fuel|carbon|emissions|nuclear (?:power|energy|reactor|plant|fusion|grid)|reactor|energy|gas|fuel|coal|thermal|boiling|earthquake|tectonic|volcanic|water)\b",
            re.IGNORECASE,
        ),
    ),
    (
        "Public Health",
        re.compile(
            r"\b(covid|covid-19|pandemic|pathogen|virus|vaccine|mrna|who\b|outbreak|quarantine|lockdown|nipah|ebola|polio|mpox|flu|hospital|health|booster|omicron|delta|respiratory|anomaly-19)\b",
            re.IGNORECASE,
        ),
    ),
]

MONTH_NAMES: tuple[str, ...] = (
    "",
    "January",
    "February",
    "March",
    "April",
    "May",
    "June",
    "July",
    "August",
    "September",
    "October",
    "November",
    "December",
)

EPOCH_REGISTRY: dict[int, dict[str, str]] = {
    2019: {
        "key": "0",
        "label": "2019 · Founding",
        "title": "Observance Protocol: Sol-3 Monitoring Initialisation",
        "subject": "Initial deployment of Observer Unit 11-Gamma and baseline taxonomy establishment prior to Anomaly-19.",
    },
    2020: {
        "key": "I",
        "label": "2020 · Epoch I",
        "title": "Epoch I: The Great Kinetic Stall (Earth Cycle 2020)",
        "subject": "Global onset of Anomaly-19, worldwide mobility halts, and the first phase of the Isolation Mutation.",
    },
    2021: {
        "key": "II",
        "label": "2021 · Epoch II",
        "title": "Epoch II: The Bifurcated Re-Entry (Earth Cycle 2021)",
        "subject": "Immunisation rollout, viral variants, and asymmetric reopening across sovereign hives.",
    },
    2022: {
        "key": "III",
        "label": "2022 · Epoch III",
        "title": "Epoch III: Kinetic Rupture and Synthetic Dawn (Earth Cycle 2022)",
        "subject": "Return of major European land warfare, global inflation shocks, and early mass-market synthetic intelligence.",
    },
    2023: {
        "key": "IV",
        "label": "2023 · Epoch IV",
        "title": "Epoch IV: The Algorithmic Acceleration (Earth Cycle 2023)",
        "subject": "Rapid proliferation of cognitive outsourcing, intensifying regional conflicts, and planetary thermal anomalies.",
    },
    2024: {
        "key": "V",
        "label": "2024 · Epoch V",
        "title": "Epoch V: The Sovereign Fragmentation (Earth Cycle 2024)",
        "subject": "Global electoral realignment, hardened trade and security borders, and scaling energy demands.",
    },
    2025: {
        "key": "VI",
        "label": "2025 · Epoch VI",
        "title": "Epoch VI: The Hardened Architecture (Earth Cycle 2025)",
        "subject": "Institutional consolidation of resource corridors, autonomous systems integration, and multipolar friction.",
    },
    2026: {
        "key": "VII",
        "label": "2026 · Epoch VII",
        "title": "Epoch VII: The Age of Resource Realism and Agentic Governance (Earth Cycle 2026)",
        "subject": "Active resource procurement, orbital milestones, maritime energy choke points, autonomous agentic systems, and live orbital field telemetry across Earth Cycle 2026.",
    },
    2027: {
        "key": "VIII",
        "label": "2027 · Epoch VIII",
        "title": "Epoch VIII: The Autonomous Equilibrium (Earth Cycle 2027)",
        "subject": "Sustained coexistence of hardened sovereign blocs, machine-speed digital infrastructure, orbital expansion, and planetary resource constraints across Earth Cycle 2027.",
    },
}

EPOCH_SHORT_LABELS: dict[str, str] = {
    meta["key"]: meta["label"] for meta in EPOCH_REGISTRY.values()
}


def detect_topics(text: str) -> list[str]:
    """Return matching global news topic categories for an archive entry."""
    matched = [label for label, pattern in TOPIC_RULES if pattern.search(text)]
    return matched or ["Geopolitics & Conflict"]


def to_roman_epoch(year: int) -> str:
    """Map Earth year to Directive 88 Epoch numeral (2019 -> 0, 2020 -> I, ..., 2026 -> VII, 2027 -> VIII)."""
    num = year - 2019
    if num <= 0:
        return "0"
    vals = [
        (100, "C"),
        (90, "XC"),
        (50, "L"),
        (40, "XL"),
        (10, "X"),
        (9, "IX"),
        (5, "V"),
        (4, "IV"),
        (1, "I"),
    ]
    out: list[str] = []
    for v, sym in vals:
        while num >= v:
            out.append(sym)
            num -= v
    return "".join(out)


def epoch_metadata_for_year(year: int) -> dict[str, str]:
    """Return canonical Epoch metadata for any Earth cycle year (with automatic fallback for 2028+)."""
    if year in EPOCH_REGISTRY:
        return dict(EPOCH_REGISTRY[year])
    key = to_roman_epoch(year)
    return {
        "key": key,
        "label": f"{year} · Epoch {key}",
        "title": f"Epoch {key}: Sol-3 Orbital Monitoring (Earth Cycle {year})",
        "subject": f"Automated orbital field intercepts and weekly Observer Internal Logs across Earth Cycle {year}.",
    }


def compute_quarter(dt: datetime) -> str:
    """Return canonical temporal quarter string, e.g. '2026.Q4' or '2027.Q1'."""
    q = ((dt.month - 1) // 3) + 1
    return f"{dt.year}.Q{q}"


def sync_temporal_state(state: dict[str, Any], utc_now: datetime) -> bool:
    """Automatically advance state.json quarter and Epoch across quarter/year boundaries (e.g. 2026 -> 2027 Epoch VIII)."""
    changed = False
    expected_quarter = compute_quarter(utc_now)
    if state.get("current_quarter") != expected_quarter:
        state["current_quarter"] = expected_quarter
        changed = True

    meta = epoch_metadata_for_year(utc_now.year)
    expected_key = meta["key"]
    expected_prefix = f"Epoch {expected_key}:" if utc_now.year >= 2020 else "Observance Protocol"
    current_epoch = str(state.get("current_epoch", "")).strip()
    if not current_epoch or not current_epoch.startswith(expected_prefix):
        state["current_epoch"] = meta["title"]
        changed = True

    if state.get("current_epoch_key") != expected_key:
        state["current_epoch_key"] = expected_key
        changed = True

    return changed


def archive_month_heading(iso_date: str) -> str:
    """Format a uniform archive heading such as 'December 2026 // Daily Archive' from an ISO date."""
    m = re.match(r"^(\d{4})-(\d{2})-\d{2}$", iso_date.strip())
    if not m:
        return "Daily Archive"
    year_s, month_s = m.group(1), m.group(2)
    month_idx = int(month_s)
    month_name = MONTH_NAMES[month_idx] if 1 <= month_idx <= 12 else ""
    return f"{month_name} {year_s} // Daily Archive" if month_name else f"{year_s} // Daily Archive"


def format_88_code(iso_date: str, suffix: str = "") -> str:
    """Format canonical '88.(epoch).(week 01-52).(day 1-7)' coordinate from an ISO date."""
    d = date.fromisoformat(iso_date)
    epoch = to_roman_epoch(d.year)
    week = min(max(((d - date(d.year, 1, 1)).days // 7) + 1, 1), 52)
    day = d.isoweekday()
    base = f"88.{epoch}.{week:02d}.{day}"
    return f"{base}{suffix}" if suffix else base


def split_body_and_signals(full_text: str) -> tuple[str, list[dict[str, str]]]:
    """Separate narrative paragraphs from the trailing Verified Signals list."""
    blocks = [b.strip() for b in re.split(r"\n\s*\n", full_text.strip()) if b.strip()]
    body_blocks: list[str] = []
    signals: list[dict[str, str]] = []

    for block in blocks:
        lines = [ln.strip() for ln in block.splitlines() if ln.strip()]
        if lines and lines[0].lower().startswith("verified signals:"):
            signal_lines = lines[1:]
            remainder = lines[0][len("verified signals:") :].strip()
            if remainder:
                signal_lines.insert(0, remainder)
            for sig_line in signal_lines:
                item = re.sub(r"^[-*•]\s*", "", sig_line)
                url_match = re.search(r"(https?://[^\s<>]+)", item)
                if url_match:
                    url = clean_signal_url(url_match.group(1))
                    label = item[: url_match.start()].strip().rstrip(":").strip()
                    signals.append({"outlet": label or display_signal_url(url), "url": url})
                elif item:
                    signals.append({"outlet": item, "url": ""})
        else:
            body_blocks.append(" ".join(lines))

    return "\n\n".join(body_blocks), signals


def parse_frontmatter(raw_md: str) -> tuple[dict[str, str], str]:
    """Parse simple YAML frontmatter from a markdown dossier file."""
    normalized = raw_md.replace("\r\n", "\n")
    meta: dict[str, str] = {}
    if not normalized.startswith("---\n"):
        return meta, normalized
    end_idx = normalized.find("\n---\n", 4)
    if end_idx == -1:
        return meta, normalized
    fm_block = normalized[4:end_idx]
    body = normalized[end_idx + 5 :]
    for line in fm_block.splitlines():
        if ":" not in line:
            continue
        key, val = line.split(":", 1)
        meta[key.strip()] = val.strip().strip('"').strip("'")
    return meta, body


def format_utc_timestamp(ts: str) -> str:
    """Format an ISO UTC timestamp uniformly as 'YYYY-MM-DD · HH:MM UTC'."""
    m = re.match(r"^(\d{4}-\d{2}-\d{2})T(\d{2}:\d{2})", ts.strip())
    if m:
        return f"{m.group(1)} · {m.group(2)} UTC"
    return ts.strip()


def extract_live_headline_and_body(body_clean: str, fallback_title: str) -> tuple[str, str]:
    """Extract an explicit 'Headline: ...' line or derive a crisp world-news headline."""
    raw_lines = body_clean.strip().splitlines()
    if raw_lines and raw_lines[0].strip().lower().startswith("headline:"):
        headline = raw_lines[0].split(":", 1)[1].strip().rstrip(".")
        rest = "\n".join(raw_lines[1:]).strip()
        if headline and rest:
            return headline, rest

    blocks = [b.strip() for b in re.split(r"\n\s*\n", body_clean.strip()) if b.strip()]
    if not blocks:
        return fallback_title, body_clean

    # Derive a concise, readable headline from the first factual sentence
    first_para = blocks[0]
    first_sent = re.split(r"(?<=[.!?])\s+(?=[A-Z])", first_para, maxsplit=1)[0].strip()
    cleaned = re.sub(
        r"^(?:As reported by|According to|As documented by|Per)\s+[^,]{2,60},\s*",
        "",
        first_sent,
        flags=re.IGNORECASE,
    ).strip()
    cleaned = cleaned.rstrip(".")
    if cleaned:
        cleaned = cleaned[0].upper() + cleaned[1:]
    if len(cleaned) > 96:
        cut = cleaned[:96].rsplit(" ", 1)[0].rstrip(",;:")
        cleaned = f"{cut}..."
    return cleaned or fallback_title, body_clean


def load_all_live_intercepts(
    logs_dir: Path,
    state: dict[str, Any],
    current_date_iso: str | None = None,
) -> list[dict[str, Any]]:
    """Load every field intercept from src/content/logs/*.md merged with state.json.

    Entries dated on current_date_iso (UTC) remain kind='live'; entries from any
    other date automatically transition to kind='historical' under their matching Epoch.
    """
    today_iso = current_date_iso or datetime.now(timezone.utc).strftime("%Y-%m-%d")
    today_year = int(today_iso[:4]) if today_iso[:4].isdigit() else datetime.now(timezone.utc).year
    by_timestamp: dict[str, dict[str, Any]] = {}

    if logs_dir.is_dir():
        for md_path in sorted(logs_dir.glob("*.md")):
            raw_md = md_path.read_text(encoding="utf-8")
            meta, body = parse_frontmatter(raw_md)
            pub_date = meta.get("pubDate") or md_path.stem
            pub_year = int(pub_date[:4]) if pub_date[:4].isdigit() else today_year
            pub_month = int(pub_date[5:7]) if len(pub_date) >= 7 and pub_date[5:7].isdigit() else 1
            default_quarter = f"{pub_year}.Q{((pub_month - 1) // 3) + 1}"
            epoch_title = meta.get("epoch") or epoch_metadata_for_year(pub_year)["title"]
            quarter = meta.get("quarter") or default_quarter

            sections = re.split(r"(?m)^##\s+Intercept\s+", body)
            for sec in sections[1:]:
                lines = sec.splitlines()
                if not lines:
                    continue
                ts = lines[0].strip()
                rest = "\n".join(lines[1:]).strip()
                rest = re.sub(r"<!--\s*model:\s*[^>]+-->", "", rest).strip()
                rest = re.sub(r"\n+---\s*$", "", rest).strip()
                if not ts or not rest:
                    continue
                date_str = ts[:10] if re.match(r"^\d{4}-\d{2}-\d{2}", ts) else pub_date
                by_timestamp[ts] = {
                    "timestamp": ts,
                    "date": date_str,
                    "epoch_title": epoch_title,
                    "quarter": quarter,
                    "full_text": rest,
                }

    for item in state.get("recent_intercepts", []):
        ts = str(item.get("timestamp", "")).strip()
        full_text = str(item.get("full_text", item.get("summary", ""))).strip()
        if not ts or not full_text:
            continue
        if ts not in by_timestamp:
            date_str = ts[:10] if re.match(r"^\d{4}-\d{2}-\d{2}", ts) else today_iso
            item_year = int(date_str[:4]) if date_str[:4].isdigit() else today_year
            item_month = int(date_str[5:7]) if len(date_str) >= 7 and date_str[5:7].isdigit() else 1
            by_timestamp[ts] = {
                "timestamp": ts,
                "date": date_str,
                "epoch_title": epoch_metadata_for_year(item_year)["title"],
                "quarter": f"{item_year}.Q{((item_month - 1) // 3) + 1}",
                "full_text": full_text,
            }

    ordered = sorted(by_timestamp.values(), key=lambda x: x["timestamp"])
    date_seen: Counter[str] = Counter()
    entries: list[dict[str, Any]] = []
    for idx, item in enumerate(ordered, start=1):
        raw_body, signals = split_body_and_signals(item["full_text"])
        ts = item["timestamp"]
        date_str = item["date"]
        year = int(date_str[:4]) if date_str[:4].isdigit() else today_year
        date_seen[date_str] += 1
        # Always include a stable two-digit sequence suffix (-01, -02, ...) so the
        # first intercept of a day never mutates its canonical ID/URL or RSS GUID
        # when a second intercept is logged later in the same UTC day.
        suffix = f"-{date_seen[date_str]:02d}"
        entry_id = format_88_code(date_str, suffix=suffix)
        headline, body_clean = extract_live_headline_and_body(raw_body, f"Field Intercept {entry_id}")
        uniform_date = format_utc_timestamp(ts)
        is_today = date_str == today_iso
        entry_kind = "live" if is_today else "historical"
        month_heading = (
            f"Live Telemetry Stream ({item['quarter']})"
            if is_today
            else archive_month_heading(date_str)
        )
        epoch_title = item["epoch_title"] or epoch_metadata_for_year(year)["title"]
        content_corpus = f"{headline} {body_clean}"
        entries.append(
            {
                "id": entry_id,
                "kind": entry_kind,
                "epoch_key": to_roman_epoch(year),
                "epoch_title": epoch_title,
                "quarter": item["quarter"],
                "year": year,
                "date": date_str,
                "sort_key": ts,
                "date_range": uniform_date,
                "month_heading": month_heading,
                "status": "",
                "title": headline,
                "body": _collapse_repeated_inference_tags(body_clean),
                "signals": signals,
                "topics": detect_topics(content_corpus),
            }
        )
    return entries


def iso_week_key(dt: datetime) -> str:
    """Return canonical ISO week identifier, e.g. '2026-W50'."""
    iso = dt.isocalendar()
    return f"{iso.year}-W{iso.week:02d}"


def iso_week_entry_code(week_key: str) -> str:
    """Format '2026-W50' as '2026.W50' to match historical Entry YYYY.xx style."""
    return week_key.replace("-", ".")


def iso_week_date_bounds(week_key: str) -> tuple[str, str]:
    """Return (monday_iso, sunday_iso) for an ISO week key like '2026-W50'."""
    year_s, week_s = week_key.split("-W", 1)
    year = int(year_s)
    week = int(week_s)
    monday = date.fromisocalendar(year, week, 1)
    sunday = date.fromisocalendar(year, week, 7)
    return monday.isoformat(), sunday.isoformat()


def next_weekly_synthesis_label(utc_now: datetime, last_week: str | None) -> str:
    """Return a uniform ISO string describing the next scheduled weekly synthesis."""
    cur_week = iso_week_key(utc_now)
    _, cur_sunday = iso_week_date_bounds(cur_week)
    cur_sun_dt = datetime.fromisoformat(f"{cur_sunday}T{INTERNAL_LOG_SUNDAY_HOUR_UTC:02d}:00:00+00:00")
    if last_week == cur_week or utc_now >= cur_sun_dt:
        next_monday = date.fromisoformat(cur_sunday) + timedelta(days=1)
        next_week = iso_week_key(datetime(next_monday.year, next_monday.month, next_monday.day, tzinfo=timezone.utc))
        _, next_sunday = iso_week_date_bounds(next_week)
        return f"{next_sunday} · {INTERNAL_LOG_SUNDAY_HOUR_UTC:02d}:00 UTC (Entry {iso_week_entry_code(next_week)})"
    return f"{cur_sunday} · {INTERNAL_LOG_SUNDAY_HOUR_UTC:02d}:00 UTC (Entry {iso_week_entry_code(cur_week)})"


def intercepts_for_iso_week(live_intercepts: list[dict[str, Any]], week_key: str) -> list[dict[str, Any]]:
    """Return all live intercepts whose UTC date falls within week_key."""
    start_date, end_date = iso_week_date_bounds(week_key)
    return [e for e in live_intercepts if start_date <= e["date"] <= end_date]


def determine_internal_log_target_week(
    state: dict[str, Any],
    utc_now: datetime,
    live_intercepts: list[dict[str, Any]],
    internal_logs_dir: Path,
    force: bool = False,
) -> str | None:
    """Decide whether an Observer Internal Log should be generated on this run."""
    cur_week = iso_week_key(utc_now)
    if force:
        return cur_week if live_intercepts else None

    last_week = state.get("last_internal_log_week")

    # Standard weekly synthesis window: Sunday >= 18:00 UTC
    if utc_now.weekday() == 6 and utc_now.hour >= INTERNAL_LOG_SUNDAY_HOUR_UTC:
        target_path = internal_logs_dir / f"{cur_week}.md"
        if last_week != cur_week and not target_path.exists():
            if intercepts_for_iso_week(live_intercepts, cur_week):
                return cur_week

    # Catch-up window if Sunday's late runs were skipped: Monday before 06:00 UTC
    if utc_now.weekday() == 0 and utc_now.hour < 6:
        prev_week = iso_week_key(utc_now - timedelta(days=1))
        target_path = internal_logs_dir / f"{prev_week}.md"
        if last_week != prev_week and not target_path.exists():
            if intercepts_for_iso_week(live_intercepts, prev_week):
                return prev_week

    return None


def build_internal_log_prompt(
    week_key: str,
    week_intercepts: list[dict[str, Any]],
    previous_internal_log: dict[str, Any] | None,
    state: dict[str, Any],
    utc_now: datetime,
) -> str:
    """Construct the Gemini prompt to synthesise a weekly Observer Internal Log."""
    start_date, end_date = iso_week_date_bounds(week_key)
    entry_code = iso_week_entry_code(week_key)

    prev_block = "None available."
    if previous_internal_log:
        prev_block = (
            f"{previous_internal_log.get('title', 'Previous Internal Log')} "
            f"({previous_internal_log.get('date_range', '')}):\n"
            f"{previous_internal_log.get('body', '')}"
        )

    intercept_lines: list[str] = []
    for item in week_intercepts[-35:]:
        intercept_lines.append(f"- [{item['date_range']}] ({item['id']}) {item['body']}")
    intercepts_block = "\n\n".join(intercept_lines)

    return f"""Current Orbital Telemetry Context:
- Target Observer Internal Log: Entry {entry_code}
- ISO Week Span: {start_date} to {end_date}
- UTC Generation Timestamp: {utc_now.strftime('%Y-%m-%dT%H:%M:%SZ')}
- Current Epoch: {state.get('current_epoch', 'Unknown')}
- Current Quarter: {state.get('current_quarter', 'Unknown')}

Previous Observer Internal Log (for voice and thematic continuity):
{prev_block}

Verified Field Intercepts Logged During This Week ({len(week_intercepts)} total):
{intercepts_block}

Task Instructions:
Write an Observer Internal Log (Entry {entry_code}) in a clinical, detached, third-person institutional voice (no first-person pronouns or narrator commentary), matching the tone and cadence of the standardised archive.

1. Line 1 MUST be strictly: `Status: <2 to 4 word clinical phase descriptor>` (for example `Status: Active Resource Siege` or `Status: Algorithmic Compression`).
2. Leave one blank line, then write strictly between 110 and 170 words total across exactly two short synthesis paragraphs:
   - Paragraph 1: Do NOT recap headlines one by one. Step back to high-level structural synthesis and identify the overarching geopolitical, economic, or institutional pattern across this week's logged intercepts in plain institutional English (citing relevant archive coordinates where natural). NEVER use sci-fi lore jargon (such as "bipeds", "Primary Shell", "Synthetic Mirror", "Digital Cave", "Kinetic Stall", "Global Nervous System", "Agentic Delegate", or "Hardened Hive").
   - Paragraph 2: Begin ONCE with `[Inference] ` (do NOT repeat `[Inference]` on later sentences in the same paragraph) and diagnose the underlying structural driver or strategic consequence in 2 to 3 crisp sentences in plain institutional English.
3. Output plain text only (no title header, no markdown bolding, no bullet lists, no code fences, no emojis, and no em-dashes or en-dashes). Write strictly in Australian English.
"""


def parse_internal_log_response(raw_text: str) -> tuple[str, str]:
    """Extract optional leading 'Status: ...' line and body from generated internal log text."""
    cleaned = sanitise_output(raw_text)
    lines = cleaned.splitlines()
    status = "Active Orbital Synthesis"
    body_lines = lines
    if lines and lines[0].strip().lower().startswith("status:"):
        parsed_status = lines[0].split(":", 1)[1].strip().strip(".")
        if parsed_status:
            status = parsed_status
        body_lines = lines[1:]
    body = "\n".join(body_lines).strip()
    return status, body


def write_internal_log_markdown(
    internal_logs_dir: Path,
    week_key: str,
    utc_now: datetime,
    state: dict[str, Any],
    status: str,
    body: str,
    model_used: str,
    intercept_count: int,
) -> Path:
    """Persist a generated Observer Internal Log to src/content/internal_logs/YYYY-Www.md."""
    internal_logs_dir.mkdir(parents=True, exist_ok=True)
    start_date, end_date = iso_week_date_bounds(week_key)
    entry_code = iso_week_entry_code(week_key)
    pub_date = min(utc_now.strftime("%Y-%m-%d"), end_date)
    entry_id = format_88_code(pub_date, suffix="-INT")
    timestamp_str = utc_now.strftime("%Y-%m-%dT%H:%M:%SZ")

    def esc(val: Any) -> str:
        return str(val).replace('"', '\\"')

    content = (
        "---\n"
        f'id: "{esc(entry_id)}"\n'
        f'title: "Observer Internal Log: Entry {esc(entry_code)}"\n'
        f'pubDate: "{esc(pub_date)}"\n'
        f'timestamp: "{esc(timestamp_str)}"\n'
        f'dateRange: "{esc(start_date)} → {esc(end_date)}"\n'
        f'isoWeek: "{esc(week_key)}"\n'
        f'epoch: "{esc(state.get("current_epoch", ""))}"\n'
        f'quarter: "{esc(state.get("current_quarter", ""))}"\n'
        f'status: "{esc(status)}"\n'
        f"interceptsSynthesised: {intercept_count}\n"
        "---\n\n"
        f"<!-- model: {model_used} -->\n\n"
        f"{body}\n"
    )
    out_path = internal_logs_dir / f"{week_key}.md"
    out_path.write_text(content, encoding="utf-8")
    return out_path


def load_all_live_internal_logs(internal_logs_dir: Path, state: dict[str, Any]) -> list[dict[str, Any]]:
    """Load all live generated Observer Internal Logs from src/content/internal_logs/*.md."""
    entries: list[dict[str, Any]] = []
    if not internal_logs_dir.is_dir():
        return entries

    for md_path in sorted(internal_logs_dir.glob("*.md")):
        raw_md = md_path.read_text(encoding="utf-8")
        meta, body = parse_frontmatter(raw_md)
        body = re.sub(r"<!--\s*model:\s*[^>]+-->", "", body).strip()
        if not body:
            continue

        iso_week = meta.get("isoWeek") or md_path.stem
        entry_code = iso_week_entry_code(iso_week)
        entry_id = meta.get("id") or f"LOG-{entry_code}"
        title = meta.get("title") or f"Observer Internal Log: Entry {entry_code}"
        fallback_date = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        if re.match(r"^\d{4}-W\d{2}$", iso_week):
            try:
                _, fallback_date = iso_week_date_bounds(iso_week)
            except ValueError:
                pass
        date_str = meta.get("pubDate") or fallback_date
        ts = meta.get("timestamp") or f"{date_str}T23:59:59Z"
        date_range = meta.get("dateRange") or f"Entry {entry_code}"
        year = int(date_str[:4]) if date_str[:4].isdigit() else datetime.now(timezone.utc).year
        month_num = int(date_str[5:7]) if len(date_str) >= 7 and date_str[5:7].isdigit() else 1
        epoch_title = meta.get("epoch") or epoch_metadata_for_year(year)["title"]
        quarter = meta.get("quarter") or f"{year}.Q{((month_num - 1) // 3) + 1}"
        status = meta.get("status") or ""
        month_heading = f"Weekly Synthesis // {iso_week}"
        content_corpus = f"{title} {status} {body}"

        entries.append(
            {
                "id": entry_id,
                "kind": "internal_log",
                "epoch_key": to_roman_epoch(year),
                "epoch_title": epoch_title,
                "quarter": quarter,
                "year": year,
                "date": date_str,
                "sort_key": ts,
                "date_range": date_range,
                "month_heading": month_heading,
                "status": status,
                "title": title,
                "body": body,
                "signals": [],
                "topics": detect_topics(content_corpus),
            }
        )

    return entries


def determine_daily_digest_target_date(
    state: dict[str, Any],
    utc_now: datetime,
    field_intercepts: list[dict[str, Any]],
    digests_dir: Path,
    force: bool = False,
) -> str | None:
    """Decide whether a Daily Planetary Digest should be generated for today (UTC)."""
    today_iso = utc_now.strftime("%Y-%m-%d")
    today_items = [e for e in field_intercepts if e["date"] == today_iso]
    if force:
        if today_items:
            return today_iso
        # Fall back to the most recent date with logged intercepts when forced early in the UTC day
        if field_intercepts:
            return max(e["date"] for e in field_intercepts)
        return None

    if utc_now.hour < DAILY_DIGEST_HOUR_UTC:
        return None
    if state.get("last_daily_digest_date") == today_iso:
        return None
    if (digests_dir / f"{today_iso}.md").exists():
        return None
    if len(today_items) < DAILY_DIGEST_MIN_INTERCEPTS:
        return None
    return today_iso


def build_daily_digest_prompt(
    target_date: str,
    day_intercepts: list[dict[str, Any]],
    state: dict[str, Any],
    utc_now: datetime,
    recent_digest_titles: list[str] | None = None,
) -> str:
    """Construct the Gemini prompt to synthesise a crisp end-of-day Daily Planetary Digest."""
    lines: list[str] = []
    for item in day_intercepts:
        lines.append(f"- [{item['id']}] ({item['date_range']}) {item['title']}: {item['body']}")
    block = "\n\n".join(lines)

    recent_digests_section = ""
    if recent_digest_titles:
        digest_list = "\n".join(f"- {t}" for t in recent_digest_titles[-6:])
        recent_digests_section = (
            f"\nRecent Daily Digest Headlines (DO NOT repeat their phrasing, cadence, or verb skeleton):\n"
            f"{digest_list}\n"
        )

    return f"""Current Orbital Telemetry Context:
- Target Daily Planetary Digest Date: {target_date}
- UTC Generation Timestamp: {utc_now.strftime('%Y-%m-%dT%H:%M:%SZ')}
- Current Epoch: {state.get('current_epoch', 'Unknown')}
- Current Quarter: {state.get('current_quarter', 'Unknown')}
{recent_digests_section}
Verified Field Intercepts Logged on {target_date} ({len(day_intercepts)} total):
{block}

Task Instructions:
Write a concise end-of-day Daily Planetary Digest for {target_date} in a crisp, clinical, institutional voice (third-person only, no first-person commentary).
1. Line 1 MUST be: `Headline: <concise 6-12 word synthesis headline grounded in the day's actual anchor events>`, followed by a blank line. NEVER use generic macro-cliches such as "Reshape Global Order", "Reshape Global Power", "Reshape Global Governance", "Global Geopolitical Shifts", or "Strain Under Concentrated Geopolitical Pressure". Deliberately vary the structure against Recent Daily Digest Headlines: rotate among concrete anchor summaries (e.g. `Veto Overrides, TikTok Fines, and Tighter AI Chip Caps`), colon-framed leads (e.g. `Hormuz Mines and Tariff Deals: Leverage Replaces Consensus`), tight thematic noun phrases, and crisp active declarations naming real actors or mechanisms.
2. Write strictly between 110 and 160 words across exactly two short paragraphs:
   - Paragraph 1: Distil the 3 to 5 most consequential empirical developments logged on {target_date} into one tight, scannable factual briefing in plain institutional English (no bullet points, no filler, no sci-fi lore jargon).
   - Paragraph 2: Begin ONCE with `[Inference] ` (do NOT repeat `[Inference]` on later sentences in the same paragraph). Identify the common structural current linking the day's events in 2 to 3 crisp sentences, avoiding repetitive boilerplate like "the highest-likelihood explanation is" or "highlights ongoing friction", and using plain institutional English with no sci-fi taxonomy terms.
3. Plain text only (no markdown headings, no bolding, no code fences, no emojis, and no em-dashes or en-dashes). Strictly Australian English.
"""


def write_daily_digest_markdown(
    digests_dir: Path,
    target_date: str,
    utc_now: datetime,
    state: dict[str, Any],
    headline: str,
    body: str,
    model_used: str,
    intercept_count: int,
) -> Path:
    """Persist a generated Daily Planetary Digest to src/content/digests/YYYY-MM-DD.md."""
    digests_dir.mkdir(parents=True, exist_ok=True)
    entry_id = format_88_code(target_date, suffix="-DIG")
    timestamp_str = f"{target_date}T23:55:00Z"

    def esc(val: Any) -> str:
        return str(val).replace('"', '\\"')

    content = (
        "---\n"
        f'id: "{esc(entry_id)}"\n'
        f'title: "{esc(headline)}"\n'
        f'pubDate: "{esc(target_date)}"\n'
        f'timestamp: "{esc(timestamp_str)}"\n'
        f'epoch: "{esc(state.get("current_epoch", ""))}"\n'
        f'quarter: "{esc(state.get("current_quarter", ""))}"\n'
        f"interceptsSummarised: {intercept_count}\n"
        "---\n\n"
        f"<!-- model: {model_used} -->\n\n"
        f"{body}\n"
    )
    out_path = digests_dir / f"{target_date}.md"
    out_path.write_text(content, encoding="utf-8")
    return out_path


def load_all_daily_digests(digests_dir: Path, state: dict[str, Any]) -> list[dict[str, Any]]:
    """Load all Daily Planetary Digests from src/content/digests/*.md."""
    entries: list[dict[str, Any]] = []
    if not digests_dir.is_dir():
        return entries

    for md_path in sorted(digests_dir.glob("*.md")):
        raw_md = md_path.read_text(encoding="utf-8")
        meta, body = parse_frontmatter(raw_md)
        body = re.sub(r"<!--\s*model:\s*[^>]+-->", "", body).strip()
        if not body:
            continue

        date_str = meta.get("pubDate") or md_path.stem
        year = int(date_str[:4]) if date_str[:4].isdigit() else datetime.now(timezone.utc).year
        month_num = int(date_str[5:7]) if len(date_str) >= 7 and date_str[5:7].isdigit() else 1
        entry_id = meta.get("id") or format_88_code(date_str, suffix="-DIG")
        title = meta.get("title") or f"Daily Planetary Digest: {date_str}"
        ts = meta.get("timestamp") or f"{date_str}T23:55:00Z"
        epoch_title = meta.get("epoch") or epoch_metadata_for_year(year)["title"]
        quarter = meta.get("quarter") or f"{year}.Q{((month_num - 1) // 3) + 1}"
        month_heading = f"Daily Planetary Digest // {date_str}"
        content_corpus = f"{title} {body}"

        entries.append(
            {
                "id": entry_id,
                "kind": "daily_digest",
                "epoch_key": to_roman_epoch(year),
                "epoch_title": epoch_title,
                "quarter": quarter,
                "year": year,
                "date": date_str,
                "sort_key": ts,
                "date_range": f"{date_str} · Daily Digest",
                "month_heading": month_heading,
                "status": "",
                "title": title,
                "body": body,
                "signals": [],
                "topics": detect_topics(content_corpus),
            }
        )

    return entries


def load_historical_archive(historical_dir: Path) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Load all structured historical epoch archives from src/content/historical/*.json."""
    entries: list[dict[str, Any]] = []
    epoch_metas: list[dict[str, Any]] = []

    if not historical_dir.is_dir():
        return entries, epoch_metas

    global_seq = 0
    for json_path in sorted(historical_dir.glob("*.json")):
        data = json.loads(json_path.read_text(encoding="utf-8"))
        epoch_key = str(data.get("epoch_key", json_path.stem))
        epoch_title = str(data.get("epoch_title", epoch_key))
        subject = str(data.get("subject", ""))
        year = int(data.get("year", 2020))
        raw_entries = data.get("entries", [])

        epoch_metas.append(
            {
                "key": epoch_key,
                "label": EPOCH_SHORT_LABELS.get(epoch_key, epoch_title),
                "title": epoch_title,
                "subject": subject,
                "year": year,
                "count": len(raw_entries),
            }
        )

        for item in raw_entries:
            global_seq += 1
            date_str = str(item.get("date", f"{year}-01-01"))
            entry_id = str(item.get("id", f"HIST-{global_seq:04d}"))
            title = str(item.get("title", entry_id))
            body = str(item.get("body", "")).strip()
            month_heading = str(item.get("month_heading", ""))
            kind = str(item.get("kind", "historical"))
            date_range = str(item.get("date_range", date_str))
            status = str(item.get("status", "")).strip()
            raw_signals = item.get("signals") or []
            cleaned_signals: list[dict[str, str]] = []
            for sig in raw_signals:
                if not isinstance(sig, dict):
                    continue
                outlet = str(sig.get("outlet", "")).strip()
                url = clean_signal_url(str(sig.get("url", "")).strip())
                if outlet and url:
                    cleaned_signals.append({"outlet": outlet, "url": url})
            content_corpus = f"{title} {status} {body}"

            entries.append(
                {
                    "id": entry_id,
                    "kind": kind,
                    "epoch_key": epoch_key,
                    "epoch_title": epoch_title,
                    "quarter": "",
                    "year": int(date_str[:4]) if date_str[:4].isdigit() else year,
                    "date": date_str,
                    "sort_key": f"{date_str}#{global_seq:04d}",
                    "date_range": date_range,
                    "month_heading": month_heading,
                    "status": status,
                    "title": title,
                    "body": _collapse_repeated_inference_tags(body),
                    "signals": cleaned_signals,
                    "topics": detect_topics(content_corpus),
                }
            )

    return entries, epoch_metas


def build_archive_index(
    state: dict[str, Any],
    utc_now: datetime,
    logs_dir: Path,
    internal_logs_dir: Path,
    historical_dir: Path,
    output_path: Path,
    digests_dir: Path | None = None,
) -> dict[str, Any]:
    """Compile the unified historical + live + digest search index at site/archive-index.json."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    current_date_iso = utc_now.strftime("%Y-%m-%d")
    historical_entries, historical_epochs = load_historical_archive(historical_dir)
    live_entries = load_all_live_intercepts(logs_dir, state, current_date_iso=current_date_iso)
    live_internal_logs = load_all_live_internal_logs(internal_logs_dir, state)
    daily_digests = load_all_daily_digests(digests_dir or DIGESTS_DIR, state)

    all_entries = sorted(
        historical_entries + live_entries + live_internal_logs + daily_digests,
        key=lambda e: e["sort_key"],
        reverse=True,
    )

    internal_logs_sorted = [e for e in all_entries if e["kind"] == "internal_log"]
    latest_internal_log = internal_logs_sorted[0] if internal_logs_sorted else None
    live_today_count = sum(1 for e in all_entries if e["kind"] == "live")
    historical_kind_count = sum(1 for e in all_entries if e["kind"] == "historical")
    archived_total_count = len(all_entries) - live_today_count

    # Group all entries (historical + live + internal logs) cleanly under their unified Epoch
    epochs_by_key: dict[str, dict[str, Any]] = {
        m["key"]: {**m, "count": 0} for m in historical_epochs
    }
    for entry in all_entries:
        ek = entry["epoch_key"]
        if ek not in epochs_by_key:
            yr = int(entry.get("year", utc_now.year))
            ep_meta = epoch_metadata_for_year(yr)
            epochs_by_key[ek] = {
                "key": ek,
                "label": ep_meta["label"],
                "title": ep_meta["title"],
                "subject": ep_meta["subject"],
                "year": yr,
                "count": 0,
            }
        epochs_by_key[ek]["count"] += 1

    epochs_ordered = sorted(
        epochs_by_key.values(),
        key=lambda m: (m["year"], m["key"]),
        reverse=True,
    )
    min_date = min((e["date"] for e in all_entries), default="2019-12-24")
    max_date = max((e["date"] for e in all_entries), default=current_date_iso)
    max_year = max(utc_now.year, int(max_date[:4]) if max_date[:4].isdigit() else utc_now.year)

    index_payload: dict[str, Any] = {
        "generated_at": utc_now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "current_date": current_date_iso,
        "current_epoch": str(state.get("current_epoch", epoch_metadata_for_year(utc_now.year)["title"])),
        "current_epoch_key": to_roman_epoch(utc_now.year),
        "current_quarter": str(state.get("current_quarter", compute_quarter(utc_now))),
        "total_entries": len(all_entries),
        "live_count": live_today_count,
        "archived_count": archived_total_count,
        "live_internal_log_count": len(live_internal_logs),
        "internal_log_count": len(internal_logs_sorted),
        "historical_count": historical_kind_count,
        "min_date": min_date,
        "max_date": max_date,
        "max_year": max_year,
        "next_internal_log_schedule": next_weekly_synthesis_label(utc_now, state.get("last_internal_log_week")),
        "latest_internal_log": latest_internal_log,
        "epochs": epochs_ordered,
        "topics": [label for label, _ in TOPIC_RULES],
        "entries": all_entries,
    }

    output_path.write_text(
        json.dumps(index_payload, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )
    return index_payload


RSS_PAGE_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en-AU">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="theme-color" content="#070b0a">
  <title>RSS Feed · Directive 88-Alpha</title>
  <meta name="description" content="Subscribe to Directive 88-Alpha via RSS 2.0 for daily global news intercepts, weekly summaries, and Directorate synthesis briefings.">
  <meta name="robots" content="max-image-preview:large">
  <meta property="og:site_name" content="Directive 88-Alpha">
  <meta property="og:title" content="RSS Feed · Directive 88-Alpha">
  <meta property="og:description" content="Subscribe to Directive 88-Alpha via RSS 2.0 for daily global news intercepts, weekly summaries, and Directorate synthesis briefings.">
  <meta property="og:type" content="website">
  <meta property="og:url" content="https://directive88.org/rss">
  <meta property="og:image" content="https://directive88.org/og-card.jpg">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:image" content="https://directive88.org/og-card.jpg">
  <link rel="canonical" href="https://directive88.org/rss">
  <link rel="alternate" type="application/rss+xml" title="Directive 88-Alpha Global News Feed" href="./feed.xml">
  <link rel="icon" href="/favicon.ico" sizes="32x32">
  <link rel="icon" type="image/png" sizes="32x32" href="/favicon-32x32.png">
  <link rel="icon" type="image/png" sizes="48x48" href="/favicon-48x48.png">
  <link rel="icon" type="image/png" sizes="96x96" href="/favicon-96x96.png">
  <link rel="icon" type="image/svg+xml" href="/favicon.svg">
  <link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">
  <link rel="manifest" href="/site.webmanifest">
  <style>
    :root {
      --bg: #070b0a;
      --surface: #0c1412;
      --surface-alt: #101c19;
      --surface-hover: #142420;
      --inset: #060a09;
      --border: #1e3a32;
      --border-bright: #2e6052;
      --text: #d7e7e0;
      --text-muted: #84a498;
      --heading: #f0faf6;
      --accent: #45e6a8;
      --accent-dim: rgba(69, 230, 168, 0.12);
      --cyan: #5fd7e6;
      --cyan-dim: rgba(95, 215, 230, 0.12);
      --inference: #f2c14e;
      --inference-bg: rgba(242, 193, 78, 0.12);
      --link: #66d9ef;
      --mono: "Cascadia Code", "JetBrains Mono", "Fira Code", Consolas, "Courier New", monospace;
    }

    :root[data-theme="amber"] {
      --bg: #0c0804;
      --surface: #140e07;
      --surface-alt: #1b130a;
      --surface-hover: #24190d;
      --inset: #080502;
      --border: #3d2a14;
      --border-bright: #66461f;
      --text: #ead9be;
      --text-muted: #ad926e;
      --heading: #fff4e0;
      --accent: #ffb84d;
      --accent-dim: rgba(255, 184, 77, 0.14);
      --cyan: #f59e0b;
      --cyan-dim: rgba(245, 158, 11, 0.14);
      --inference: #ff8559;
      --inference-bg: rgba(255, 133, 89, 0.14);
      --hit-bg: rgba(255, 184, 77, 0.34);
      --hit-text: #fff7e6;
      --link: #ffd080;
    }

    :root[data-theme="slate"] {
      --bg: #070a10;
      --surface: #0d121d;
      --surface-alt: #131b2b;
      --surface-hover: #192338;
      --inset: #05080d;
      --border: #20304a;
      --border-bright: #334c75;
      --text: #d6e2f5;
      --text-muted: #8ea3c7;
      --heading: #f0f6ff;
      --accent: #7dd3fc;
      --accent-dim: rgba(125, 211, 252, 0.13);
      --cyan: #a78bfa;
      --cyan-dim: rgba(167, 139, 250, 0.13);
      --inference: #fbbf24;
      --inference-bg: rgba(251, 191, 36, 0.13);
      --hit-bg: rgba(251, 191, 36, 0.32);
      --hit-text: #fffbeb;
      --link: #93c5fd;
    }

    :root[data-theme="violet"] {
      --bg: #090612;
      --surface: #120d21;
      --surface-alt: #1a1230;
      --surface-hover: #241942;
      --inset: #06040d;
      --border: #332459;
      --border-bright: #583f96;
      --text: #e3dbf7;
      --text-muted: #a697cc;
      --heading: #f8f5ff;
      --accent: #c084fc;
      --accent-dim: rgba(192, 132, 252, 0.15);
      --cyan: #67e8f9;
      --cyan-dim: rgba(103, 232, 249, 0.14);
      --inference: #fbbf24;
      --inference-bg: rgba(251, 191, 36, 0.14);
      --hit-bg: rgba(192, 132, 252, 0.34);
      --hit-text: #faf5ff;
      --link: #d8b4fe;
    }

    :root[data-theme="dark"] {
      --bg: #0a0a0c;
      --surface: #131317;
      --surface-alt: #1c1c22;
      --surface-hover: #25252d;
      --inset: #070709;
      --border: #2c2c35;
      --border-bright: #4b4b59;
      --text: #e4e4e9;
      --text-muted: #9e9eab;
      --heading: #ffffff;
      --accent: #e4e4e9;
      --accent-dim: rgba(228, 228, 233, 0.12);
      --cyan: #93c5fd;
      --cyan-dim: rgba(147, 197, 253, 0.13);
      --inference: #f5c249;
      --inference-bg: rgba(245, 194, 73, 0.14);
      --hit-bg: rgba(245, 194, 73, 0.32);
      --hit-text: #fffbeb;
      --link: #93c5fd;
    }

    :root[data-theme="manual"] {
      --bg: #f2f3ef;
      --surface: #ffffff;
      --surface-alt: #eaede8;
      --surface-hover: #dfe4dc;
      --inset: #f6f8f5;
      --border: #c6cec8;
      --border-bright: #7d8d84;
      --text: #14201c;
      --text-muted: #42544d;
      --heading: #08120e;
      --accent: #095c3f;
      --accent-dim: rgba(9, 92, 63, 0.11);
      --cyan: #065a70;
      --cyan-dim: rgba(6, 90, 112, 0.11);
      --inference: #8a4b00;
      --inference-bg: rgba(138, 75, 0, 0.11);
      --hit-bg: rgba(217, 140, 0, 0.28);
      --hit-text: #08120e;
      --link: #074f6b;
    }

    :root[data-theme="manual"] body {
      background-image: none !important;
      background-color: var(--bg) !important;
    }

    :root[data-theme="manual"] .station-header,
    :root[data-theme="manual"] .glossary-modal,
    :root[data-theme="manual"] .card,
    :root[data-theme="manual"] .intercept-card,
    :root[data-theme="manual"] .search-console,
    :root[data-theme="manual"] .sidebar-card,
    :root[data-theme="manual"] .orbit-card {
      box-shadow: 0 2px 10px rgba(10, 22, 18, 0.06);
    }

    :root[data-theme="manual"] .inference-para {
      background: #fdf6ea;
      border-left-color: var(--inference);
    }

    :root[data-theme="manual"] .internal-log-panel,
    :root[data-theme="manual"] .intercept-card.kind-internal_log {
      background: #fffcf5;
      border-color: #d9b87a;
    }

    :root[data-theme="manual"] .otd-panel {
      background: #f5fbfc;
      border-color: #8cc2cf;
    }

    :root[data-theme="manual"] .popular-panel,
    :root[data-theme="manual"] .subscribe-panel {
      background: #f4fbf8;
      border-color: #86c2ab;
    }

    :root[data-theme="manual"] .topic-badge {
      background: #e6f4ee;
      border-color: #7ab89f;
      color: var(--accent);
    }

    :root[data-theme="manual"] .tax-term::after {
      background: #ffffff;
      color: var(--text);
      border-color: var(--border-bright);
      box-shadow: 0 10px 26px rgba(10, 22, 18, 0.16);
    }

    :root[data-theme="manual"] .orbit-svg-wrap {
      background: #e9f0ed;
    }

    :root[data-theme="manual"] .orbit-land {
      fill: #d4dfd9;
      stroke: #7a9488;
    }

    :root[data-theme="manual"] .orbit-night {
      fill: rgba(15, 28, 36, 0.22);
    }

    * { box-sizing: border-box; margin: 0; padding: 0; }

    body {
      background-color: var(--bg);
      background-image:
        radial-gradient(circle at top center, rgba(69, 230, 168, 0.06), transparent 60%),
        linear-gradient(rgba(69, 230, 168, 0.025) 1px, transparent 1px);
      background-size: 100% 100%, 100% 4px;
      color: var(--text);
      font-family: var(--mono);
      line-height: 1.65;
      min-height: 100vh;
      padding: 2rem 1rem 4rem;
    }

    body.no-scanlines {
      background-image: radial-gradient(circle at top center, rgba(69, 230, 168, 0.045), transparent 60%);
      background-size: 100% 100%;
    }

    body.font-sans .intercept-para,
    body.font-sans .card-title,
    body.font-sans .internal-log-title,
    body.font-sans .station-subtitle,
    body.font-sans .otd-headline {
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, Helvetica, Arial, sans-serif;
      letter-spacing: 0.005em;
    }

    body.text-large .intercept-para {
      font-size: 1.06rem;
      line-height: 1.78;
    }

    body.text-large .card-title {
      font-size: 1.12rem;
    }

    .terminal-shell { max-width: 980px; margin: 0 auto; }

    .station-header {
      background: var(--surface);
      border: 1px solid var(--border-bright);
      border-top: 3px solid var(--accent);
      padding: 1.5rem 1.75rem;
      margin-bottom: 1.5rem;
      box-shadow: 0 12px 32px rgba(0, 0, 0, 0.45);
    }

    .status-bar {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 0.75rem;
      font-size: 0.78rem;
      letter-spacing: 0.08em;
      color: var(--accent);
      margin-bottom: 0.85rem;
      text-transform: uppercase;
    }

    .status-indicator { display: inline-flex; align-items: center; gap: 0.5rem; }

    .pulse-dot {
      width: 8px;
      height: 8px;
      border-radius: 50%;
      background: var(--accent);
      box-shadow: 0 0 8px var(--accent);
      display: inline-block;
    }

    .util-bar { display: flex; flex-wrap: wrap; gap: 0.5rem; align-items: center; }

    .util-btn {
      background: var(--surface-alt);
      color: var(--accent);
      border: 1px solid var(--border-bright);
      font-family: var(--mono);
      font-size: 0.72rem;
      padding: 0.28rem 0.7rem;
      text-decoration: none;
      cursor: pointer;
      letter-spacing: 0.05em;
      text-transform: uppercase;
      transition: background 0.15s ease, border-color 0.15s ease;
    }

    .util-btn:hover { background: var(--accent-dim); border-color: var(--accent); }

    .util-btn.secondary {
      color: var(--cyan);
      border-color: rgba(95, 215, 230, 0.4);
      background: var(--cyan-dim);
    }

    .util-btn.secondary:hover {
      background: rgba(95, 215, 230, 0.22);
      border-color: var(--cyan);
    }

    .station-brand-row {
      display: flex;
      align-items: center;
      gap: 0.7rem;
      margin-bottom: 0.38rem;
    }

    .station-logo {
      width: 38px;
      height: 38px;
      border-radius: 8px;
      border: 1px solid var(--border-bright);
      flex-shrink: 0;
      box-shadow: 0 0 14px rgba(69, 230, 168, 0.14);
    }

    .station-title {
      font-size: clamp(1.35rem, 3vw, 1.9rem);
      font-weight: 700;
      letter-spacing: 0.06em;
      color: var(--heading);
      margin-bottom: 0;
    }

    .station-subtitle { font-size: 0.88rem; color: var(--text-muted); margin-bottom: 1.15rem; }

    .rss-subscribe-box {
      background: var(--surface-alt);
      border: 1px solid var(--border);
      padding: 1rem 1.1rem;
      display: flex;
      flex-direction: column;
      gap: 0.75rem;
    }

    .rss-url-row {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 0.55rem;
    }

    .rss-url-code {
      flex: 1;
      min-width: 240px;
      background: var(--inset);
      color: var(--accent);
      border: 1px solid var(--border-bright);
      padding: 0.48rem 0.7rem;
      font-size: 0.82rem;
      word-break: break-all;
    }

    .rss-meta-row {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 0.6rem;
      font-size: 0.76rem;
      color: var(--text-muted);
    }

    .feed-section-header {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: baseline;
      gap: 0.5rem;
      border-bottom: 1px solid var(--border);
      padding-bottom: 0.55rem;
      margin-bottom: 1.2rem;
      font-size: 0.8rem;
      letter-spacing: 0.06em;
      color: var(--text-muted);
      text-transform: uppercase;
    }

    .feed-section-header strong { color: var(--accent); }

    .intercept-feed { display: flex; flex-direction: column; gap: 1.15rem; }

    .intercept-card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-left: 3px solid var(--accent);
      padding: 1.25rem 1.45rem;
    }

    .intercept-card.kind-internal_log {
      border-left-color: var(--inference);
      background: linear-gradient(90deg, rgba(242, 193, 78, 0.045), var(--surface) 38%);
    }

    .card-meta {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 0.5rem;
      padding-bottom: 0.7rem;
      margin-bottom: 0.9rem;
      border-bottom: 1px dashed var(--border);
      font-size: 0.78rem;
    }

    .meta-left { display: flex; flex-wrap: wrap; align-items: center; gap: 0.45rem; }

    .log-id {
      background: var(--accent-dim);
      color: var(--accent);
      border: 1px solid var(--border-bright);
      padding: 0.14rem 0.48rem;
      font-weight: 700;
      letter-spacing: 0.05em;
      text-decoration: none;
    }

    .kind-internal_log .log-id {
      background: var(--inference-bg);
      color: var(--inference);
      border-color: rgba(242, 193, 78, 0.4);
    }

    .kind-badge {
      font-size: 0.68rem;
      text-transform: uppercase;
      letter-spacing: 0.07em;
      padding: 0.14rem 0.42rem;
      border: 1px solid var(--border);
      color: var(--text-muted);
    }

    .status-pill {
      font-size: 0.68rem;
      letter-spacing: 0.06em;
      text-transform: uppercase;
      color: var(--inference);
      background: var(--inference-bg);
      border: 1px solid rgba(242, 193, 78, 0.42);
      padding: 0.14rem 0.48rem;
    }

    .log-time { color: var(--text-muted); letter-spacing: 0.03em; }
    .card-context { font-size: 0.76rem; color: var(--text-muted); margin-bottom: 0.55rem; }
    .card-title { font-size: 0.96rem; font-weight: 700; margin-bottom: 0.65rem; }
    .card-title a { color: var(--heading); text-decoration: none; }
    .card-title a:hover { color: var(--accent); text-decoration: underline; }
    .intercept-para { font-size: 0.92rem; margin-bottom: 0.85rem; color: var(--text); }
    .intercept-para:last-child { margin-bottom: 0; }

    .inference-para {
      background: rgba(242, 193, 78, 0.045);
      border-left: 2px solid var(--inference);
      padding: 0.65rem 0.85rem;
    }

    .inference-tag {
      display: inline-block;
      color: var(--inference);
      background: var(--inference-bg);
      padding: 0.02rem 0.35rem;
      border-radius: 2px;
      font-weight: 700;
      font-size: 0.85em;
    }

    .signals-block { margin-top: 0.95rem; padding-top: 0.8rem; border-top: 1px solid var(--border); }
    .signals-heading {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 0.45rem;
      font-size: 0.72rem;
      letter-spacing: 0.1em;
      color: var(--accent);
      margin-bottom: 0.4rem;
      font-weight: 700;
    }
    .signal-meter {
      display: inline-flex;
      align-items: center;
      gap: 0.42rem;
      font-size: 0.66rem;
      letter-spacing: 0.06em;
      color: var(--text-muted);
      font-weight: 600;
      text-transform: uppercase;
    }
    .sig-bars {
      display: inline-flex;
      align-items: flex-end;
      gap: 2px;
      height: 12px;
    }
    .sig-bars i {
      display: block;
      width: 3px;
      border-radius: 1px;
      background: var(--border-bright);
    }
    .sig-bars i:nth-child(1) { height: 4px; }
    .sig-bars i:nth-child(2) { height: 7px; }
    .sig-bars i:nth-child(3) { height: 10px; }
    .sig-bars i:nth-child(4) { height: 12px; }
    .sig-bars i.on {
      background: var(--accent);
      box-shadow: 0 0 5px var(--accent-dim);
    }
    .hud-frame {
      position: relative;
    }
    .hud-frame::before,
    .hud-frame::after {
      content: "";
      position: absolute;
      width: 9px;
      height: 9px;
      pointer-events: none;
      border-color: var(--accent);
      opacity: 0.55;
    }
    .hud-frame::before {
      bottom: -1px;
      left: -1px;
      border-bottom: 2px solid var(--accent);
      border-left: 2px solid var(--accent);
    }
    .hud-frame::after {
      bottom: -1px;
      right: -1px;
      border-bottom: 2px solid var(--accent);
      border-right: 2px solid var(--accent);
    }
    .signals-list { list-style: none; display: flex; flex-direction: column; gap: 0.3rem; font-size: 0.8rem; }
    .signals-list li { color: var(--text-muted); word-break: break-word; }
    .sig-outlet { color: var(--text); font-weight: 600; }
    .signals-list a { color: var(--link); text-decoration: none; overflow-wrap: break-word; }
    .signals-list a:hover { text-decoration: underline; }

    .tax-term {
      border-bottom: 1px dotted var(--cyan);
      color: #e6f7f2;
      position: relative;
      cursor: help;
    }

    .tax-term:hover::after,
    .tax-term:focus::after {
      content: attr(data-def);
      position: absolute;
      left: 0;
      bottom: calc(100% + 6px);
      width: max-content;
      max-width: 260px;
      background: var(--inset);
      color: #e8faf4;
      border: 1px solid var(--cyan);
      padding: 0.45rem 0.65rem;
      font-size: 0.74rem;
      line-height: 1.4;
      z-index: 40;
      box-shadow: 0 8px 20px rgba(0, 0, 0, 0.6);
      pointer-events: none;
      white-space: normal;
    }

    .card-tags { display: flex; flex-wrap: wrap; gap: 0.35rem; margin-top: 0.85rem; }
    .topic-badge {
      font-size: 0.68rem;
      color: var(--accent);
      background: var(--accent-dim);
      border: 1px solid var(--border-bright);
      padding: 0.12rem 0.45rem;
      text-decoration: none;
    }

    .station-footer {
      margin-top: 2.5rem;
      padding-top: 1rem;
      border-top: 1px solid var(--border);
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      gap: 0.5rem;
      font-size: 0.76rem;
      color: var(--text-muted);
    }

    .station-footer a { color: var(--accent); text-decoration: none; }
    .station-footer a:hover { text-decoration: underline; }

    @media (max-width: 980px) {
      .workspace-grid {
        grid-template-columns: 1fr;
      }

      .orbital-sidebar {
        position: static;
      }
    }

    @media (max-width: 640px) {
      body { padding: 1rem 0.65rem 2.5rem; }
      .station-header, .intercept-card { padding: 1rem; }
      .intercept-para { font-size: 0.88rem; }
      .tax-term:hover::after,
      .tax-term:focus::after {
        position: fixed;
        left: 50%;
        transform: translateX(-50%);
        bottom: 1rem;
        width: min(320px, calc(100vw - 2rem));
        max-width: calc(100vw - 2rem);
      }
    }
  </style>
</head>
<body>
  <main class="terminal-shell">
    <header class="station-header hud-frame">
      <div class="status-bar">
        <span class="status-indicator"><span class="pulse-dot"></span>RSS 2.0 TELEMETRY UPLINK // SOL-3 HIGH ORBIT</span>
        <div class="util-bar">
          <a href="/directorate" class="util-btn">Directorate</a>
          <a href="./index.html" class="util-btn">Return to Full Archive</a>
        </div>
      </div>
      <div class="station-brand-row">
        <img src="/logo.svg" alt="Directive 88-Alpha emblem" class="station-logo" width="38" height="38">
        <h1 class="station-title">DIRECTIVE 88-ALPHA // RSS FEED</h1>
      </div>
      <p class="station-subtitle">Subscribe in any RSS reader app (Feedly, Inoreader, NetNewsWire, Reeder) to receive automated world-news intercepts every two hours plus weekly Observer Internal Logs.</p>
      <div class="rss-subscribe-box">
        <div class="rss-url-row">
          <code id="rss-feed-url" class="rss-url-code">{{FEED_URL}}</code>
          <button type="button" id="copy-rss-btn" class="util-btn">Copy RSS URL</button>
          <a href="./feed.xml" class="util-btn secondary" target="_blank" rel="noopener noreferrer">Raw XML</a>
        </div>
        <div class="rss-meta-row">
          <div class="util-bar">
            <a href="https://feedly.com/i/subscription/feed%2Fhttps%3A%2F%2Fdirective88.org%2Ffeed.xml" class="util-btn" target="_blank" rel="noopener noreferrer">Open in Feedly</a>
            <a href="https://www.inoreader.com/feed/https%3A%2F%2Fdirective88.org%2Ffeed.xml" class="util-btn" target="_blank" rel="noopener noreferrer">Open in Inoreader</a>
          </div>
          <span>Last Sync: {{LAST_SYNC}}</span>
        </div>
      </div>
    </header>

    <div class="feed-section-header">
      <span>Latest <strong>{{ITEM_COUNT}}</strong> Broadcast Intercepts in Feed</span>
      <span>Protocol: Grounded + Causal Inference</span>
    </div>

    <section class="intercept-feed" aria-label="RSS Feed Preview">
{{RSS_CARDS}}
    </section>

    <footer class="station-footer">
      <span>&copy; {{MAX_YEAR}} DIRECTIVE 88-ALPHA // OBSERVER UNIT 11-GAMMA</span>
      <span><a href="./index.html">Browse Full Interactive Archive (2019–Present)</a> · <a href="/directorate">Directorate Briefings</a> · <a href="./feed.xml">Raw XML</a> · <a href="https://github.com/directive88/directive-88-alpha-v3/blob/main/LICENSE" target="_blank" rel="noopener noreferrer">MIT Licence</a></span>
    </footer>
  </main>

  <script>
    (function () {
      try {
        const raw = window.localStorage.getItem("d88_reader_prefs");
        if (raw) {
          const p = JSON.parse(raw);
          if (p.theme && ["phosphor", "amber", "slate", "violet", "dark", "manual"].includes(p.theme)) {
            document.documentElement.dataset.theme = p.theme;
          }
        }
      } catch (_) {}
      const btn = document.getElementById("copy-rss-btn");
      const urlEl = document.getElementById("rss-feed-url");
      if (btn && urlEl) {
        btn.addEventListener("click", () => {
          const url = urlEl.textContent.trim();
          if (navigator.clipboard && navigator.clipboard.writeText) {
            navigator.clipboard.writeText(url).catch(() => {});
          }
          btn.textContent = "Copied!";
          setTimeout(() => { btn.textContent = "Copy RSS URL"; }, 1600);
        });
      }
    })();
  </script>
</body>
</html>
"""


def entry_slug(entry_id: str) -> str:
    """Return a clean URL- and filename-safe slug for an archive entry ID."""
    return re.sub(r"[^A-Za-z0-9._-]", "_", str(entry_id).strip()) or "entry"


def entry_permalink_url(entry_id: str) -> str:
    """Return canonical public URL for a static per-entry SEO page."""
    return f"{SITE_URL}/entry/{entry_slug(entry_id)}"


ENTRY_PAGE_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en-AU">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="theme-color" content="#070b0a">
  <title>{{PAGE_TITLE}}</title>
  <meta name="description" content="{{META_DESCRIPTION}}">
  <meta name="robots" content="max-image-preview:large">
  <link rel="canonical" href="{{CANONICAL_URL}}">
  <meta property="og:site_name" content="Directive 88-Alpha">
  <meta property="og:title" content="{{OG_TITLE}}">
  <meta property="og:description" content="{{META_DESCRIPTION}}">
  <meta property="og:type" content="article">
  <meta property="og:url" content="{{CANONICAL_URL}}">
  <meta property="og:image" content="https://directive88.org/og-card.jpg">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="article:published_time" content="{{PUBLISHED_ISO}}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{{OG_TITLE}}">
  <meta name="twitter:description" content="{{META_DESCRIPTION}}">
  <meta name="twitter:image" content="https://directive88.org/og-card.jpg">
  <link rel="alternate" type="application/rss+xml" title="Directive 88-Alpha Global News Feed" href="../feed.xml">
  <link rel="icon" href="/favicon.ico" sizes="32x32">
  <link rel="icon" type="image/png" sizes="32x32" href="/favicon-32x32.png">
  <link rel="icon" type="image/png" sizes="48x48" href="/favicon-48x48.png">
  <link rel="icon" type="image/png" sizes="96x96" href="/favicon-96x96.png">
  <link rel="icon" type="image/svg+xml" href="/favicon.svg">
  <link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">
  <link rel="manifest" href="/site.webmanifest">
  <script type="application/ld+json">{{JSON_LD}}</script>
  <style>
    :root {
      --bg: #070b0a;
      --surface: #0c1412;
      --surface-alt: #101c19;
      --surface-hover: #142420;
      --inset: #060a09;
      --border: #1e3a32;
      --border-bright: #2e6052;
      --text: #d7e7e0;
      --text-muted: #84a498;
      --heading: #f0faf6;
      --accent: #45e6a8;
      --accent-dim: rgba(69, 230, 168, 0.12);
      --cyan: #5fd7e6;
      --cyan-dim: rgba(95, 215, 230, 0.12);
      --inference: #f2c14e;
      --inference-bg: rgba(242, 193, 78, 0.12);
      --link: #66d9ef;
      --mono: "Cascadia Code", "JetBrains Mono", "Fira Code", Consolas, "Courier New", monospace;
    }

    :root[data-theme="amber"] {
      --bg: #0c0804;
      --surface: #140e07;
      --surface-alt: #1b130a;
      --surface-hover: #24190d;
      --inset: #080502;
      --border: #3d2a14;
      --border-bright: #66461f;
      --text: #ead9be;
      --text-muted: #ad926e;
      --heading: #fff4e0;
      --accent: #ffb84d;
      --accent-dim: rgba(255, 184, 77, 0.14);
      --cyan: #f59e0b;
      --cyan-dim: rgba(245, 158, 11, 0.14);
      --inference: #ff8559;
      --inference-bg: rgba(255, 133, 89, 0.14);
      --hit-bg: rgba(255, 184, 77, 0.34);
      --hit-text: #fff7e6;
      --link: #ffd080;
    }

    :root[data-theme="slate"] {
      --bg: #070a10;
      --surface: #0d121d;
      --surface-alt: #131b2b;
      --surface-hover: #192338;
      --inset: #05080d;
      --border: #20304a;
      --border-bright: #334c75;
      --text: #d6e2f5;
      --text-muted: #8ea3c7;
      --heading: #f0f6ff;
      --accent: #7dd3fc;
      --accent-dim: rgba(125, 211, 252, 0.13);
      --cyan: #a78bfa;
      --cyan-dim: rgba(167, 139, 250, 0.13);
      --inference: #fbbf24;
      --inference-bg: rgba(251, 191, 36, 0.13);
      --hit-bg: rgba(251, 191, 36, 0.32);
      --hit-text: #fffbeb;
      --link: #93c5fd;
    }

    :root[data-theme="violet"] {
      --bg: #090612;
      --surface: #120d21;
      --surface-alt: #1a1230;
      --surface-hover: #241942;
      --inset: #06040d;
      --border: #332459;
      --border-bright: #583f96;
      --text: #e3dbf7;
      --text-muted: #a697cc;
      --heading: #f8f5ff;
      --accent: #c084fc;
      --accent-dim: rgba(192, 132, 252, 0.15);
      --cyan: #67e8f9;
      --cyan-dim: rgba(103, 232, 249, 0.14);
      --inference: #fbbf24;
      --inference-bg: rgba(251, 191, 36, 0.14);
      --hit-bg: rgba(192, 132, 252, 0.34);
      --hit-text: #faf5ff;
      --link: #d8b4fe;
    }

    :root[data-theme="dark"] {
      --bg: #0a0a0c;
      --surface: #131317;
      --surface-alt: #1c1c22;
      --surface-hover: #25252d;
      --inset: #070709;
      --border: #2c2c35;
      --border-bright: #4b4b59;
      --text: #e4e4e9;
      --text-muted: #9e9eab;
      --heading: #ffffff;
      --accent: #e4e4e9;
      --accent-dim: rgba(228, 228, 233, 0.12);
      --cyan: #93c5fd;
      --cyan-dim: rgba(147, 197, 253, 0.13);
      --inference: #f5c249;
      --inference-bg: rgba(245, 194, 73, 0.14);
      --hit-bg: rgba(245, 194, 73, 0.32);
      --hit-text: #fffbeb;
      --link: #93c5fd;
    }

    :root[data-theme="manual"] {
      --bg: #f2f3ef;
      --surface: #ffffff;
      --surface-alt: #eaede8;
      --surface-hover: #dfe4dc;
      --inset: #f6f8f5;
      --border: #c6cec8;
      --border-bright: #7d8d84;
      --text: #14201c;
      --text-muted: #42544d;
      --heading: #08120e;
      --accent: #095c3f;
      --accent-dim: rgba(9, 92, 63, 0.11);
      --cyan: #065a70;
      --cyan-dim: rgba(6, 90, 112, 0.11);
      --inference: #8a4b00;
      --inference-bg: rgba(138, 75, 0, 0.11);
      --hit-bg: rgba(217, 140, 0, 0.28);
      --hit-text: #08120e;
      --link: #074f6b;
    }

    :root[data-theme="manual"] body {
      background-image: none !important;
      background-color: var(--bg) !important;
    }

    :root[data-theme="manual"] .station-header,
    :root[data-theme="manual"] .glossary-modal,
    :root[data-theme="manual"] .card,
    :root[data-theme="manual"] .intercept-card,
    :root[data-theme="manual"] .search-console,
    :root[data-theme="manual"] .sidebar-card,
    :root[data-theme="manual"] .orbit-card {
      box-shadow: 0 2px 10px rgba(10, 22, 18, 0.06);
    }

    :root[data-theme="manual"] .inference-para {
      background: #fdf6ea;
      border-left-color: var(--inference);
    }

    :root[data-theme="manual"] .internal-log-panel,
    :root[data-theme="manual"] .intercept-card.kind-internal_log {
      background: #fffcf5;
      border-color: #d9b87a;
    }

    :root[data-theme="manual"] .otd-panel {
      background: #f5fbfc;
      border-color: #8cc2cf;
    }

    :root[data-theme="manual"] .popular-panel,
    :root[data-theme="manual"] .subscribe-panel {
      background: #f4fbf8;
      border-color: #86c2ab;
    }

    :root[data-theme="manual"] .topic-badge {
      background: #e6f4ee;
      border-color: #7ab89f;
      color: var(--accent);
    }

    :root[data-theme="manual"] .tax-term::after {
      background: #ffffff;
      color: var(--text);
      border-color: var(--border-bright);
      box-shadow: 0 10px 26px rgba(10, 22, 18, 0.16);
    }

    :root[data-theme="manual"] .orbit-svg-wrap {
      background: #e9f0ed;
    }

    :root[data-theme="manual"] .orbit-land {
      fill: #d4dfd9;
      stroke: #7a9488;
    }

    :root[data-theme="manual"] .orbit-night {
      fill: rgba(15, 28, 36, 0.22);
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      background-color: var(--bg);
      background-image:
        radial-gradient(circle at top center, rgba(69, 230, 168, 0.06), transparent 60%),
        linear-gradient(rgba(69, 230, 168, 0.025) 1px, transparent 1px);
      background-size: 100% 100%, 100% 4px;
      color: var(--text);
      font-family: var(--mono);
      line-height: 1.7;
      min-height: 100vh;
      padding: 2rem 1rem 4rem;
    }
    body.no-scanlines {
      background-image: radial-gradient(circle at top center, rgba(69, 230, 168, 0.045), transparent 60%);
      background-size: 100% 100%;
    }
    body.font-sans .intercept-para,
    body.font-sans h1,
    body.font-sans .related-title,
    body.font-sans .subscribe-desc {
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, Helvetica, Arial, sans-serif;
      letter-spacing: 0.005em;
    }
    body.text-large .intercept-para { font-size: 1.08rem; line-height: 1.78; }
    body.text-large h1 { font-size: clamp(1.3rem, 3vw, 1.7rem); }
    .skip-link {
      position: absolute;
      left: -9999px;
      top: 0;
      background: var(--accent);
      color: #06100c;
      padding: 0.5rem 0.9rem;
      font-weight: 700;
      z-index: 100;
      text-decoration: none;
    }
    .skip-link:focus { left: 1rem; top: 1rem; }
    .shell { max-width: 820px; margin: 0 auto; }
    .topbar {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 0.65rem;
      margin-bottom: 1.25rem;
      padding-bottom: 0.8rem;
      border-bottom: 1px solid var(--border);
      font-size: 0.78rem;
    }
    .brand {
      display: inline-flex;
      align-items: center;
      gap: 0.5rem;
      color: var(--accent);
      text-decoration: none;
      font-weight: 700;
      letter-spacing: 0.08em;
      text-transform: uppercase;
    }
    .brand-logo {
      width: 24px;
      height: 24px;
      border-radius: 5px;
      border: 1px solid var(--border-bright);
      flex-shrink: 0;
    }
    .top-actions { display: flex; flex-wrap: wrap; gap: 0.45rem; }
    .btn {
      background: var(--surface-alt);
      color: var(--accent);
      border: 1px solid var(--border-bright);
      font-family: var(--mono);
      font-size: 0.72rem;
      padding: 0.28rem 0.65rem;
      text-decoration: none;
      cursor: pointer;
      text-transform: uppercase;
      letter-spacing: 0.04em;
    }
    .btn:hover,
    .btn:focus-visible { background: var(--accent-dim); border-color: var(--accent); outline: none; }
    .card {
      background: var(--surface);
      border: 1px solid var(--border-bright);
      border-top: 3px solid var(--accent);
      padding: 1.65rem 1.85rem;
      box-shadow: 0 12px 32px rgba(0, 0, 0, 0.45);
    }
    .card.kind-internal_log { border-top-color: var(--inference); }
    .card.kind-daily_digest { border-top-color: var(--cyan); }
    .card.kind-protocol { border-top-color: var(--cyan); }
    .meta {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 0.5rem;
      padding-bottom: 0.8rem;
      margin-bottom: 1rem;
      border-bottom: 1px dashed var(--border);
      font-size: 0.78rem;
    }
    .meta-left { display: flex; flex-wrap: wrap; align-items: center; gap: 0.45rem; }
    .log-id {
      background: var(--accent-dim);
      color: var(--accent);
      border: 1px solid var(--border-bright);
      padding: 0.14rem 0.5rem;
      font-weight: 700;
    }
    .kind-internal_log .log-id {
      background: var(--inference-bg);
      color: var(--inference);
      border-color: rgba(242, 193, 78, 0.4);
    }
    .kind-daily_digest .log-id,
    .kind-protocol .log-id {
      background: var(--cyan-dim);
      color: var(--cyan);
      border-color: rgba(95, 215, 230, 0.4);
    }
    .badge {
      font-size: 0.68rem;
      text-transform: uppercase;
      letter-spacing: 0.07em;
      padding: 0.14rem 0.44rem;
      border: 1px solid var(--border);
      color: var(--text-muted);
    }
    .status-pill {
      font-size: 0.7rem;
      color: var(--inference);
      background: var(--inference-bg);
      border: 1px solid rgba(242, 193, 78, 0.35);
      padding: 0.12rem 0.45rem;
    }
    .log-time { color: var(--text-muted); }
    .context { font-size: 0.78rem; color: var(--text-muted); margin-bottom: 0.6rem; }
    h1 {
      font-size: clamp(1.2rem, 2.8vw, 1.55rem);
      line-height: 1.35;
      color: var(--heading);
      margin-bottom: 1.1rem;
    }
    .intercept-para { font-size: 0.96rem; margin-bottom: 1rem; color: var(--text); }
    .inference-para {
      background: rgba(242, 193, 78, 0.055);
      border-left: 2px solid var(--inference);
      padding: 0.8rem 1rem;
    }
    .inference-tag {
      color: var(--inference);
      background: var(--inference-bg);
      padding: 0.02rem 0.35rem;
      font-weight: 700;
      font-size: 0.88em;
    }
    .signals-block {
      margin-top: 1.1rem;
      padding-top: 0.9rem;
      border-top: 1px solid var(--border);
    }
    .signals-heading {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 0.45rem;
      font-size: 0.72rem;
      letter-spacing: 0.1em;
      color: var(--accent);
      margin-bottom: 0.4rem;
      font-weight: 700;
    }
    .signal-meter {
      display: inline-flex;
      align-items: center;
      gap: 0.42rem;
      font-size: 0.66rem;
      letter-spacing: 0.06em;
      color: var(--text-muted);
      font-weight: 600;
      text-transform: uppercase;
    }
    .sig-bars {
      display: inline-flex;
      align-items: flex-end;
      gap: 2px;
      height: 12px;
    }
    .sig-bars i {
      display: block;
      width: 3px;
      border-radius: 1px;
      background: var(--border-bright);
    }
    .sig-bars i:nth-child(1) { height: 4px; }
    .sig-bars i:nth-child(2) { height: 7px; }
    .sig-bars i:nth-child(3) { height: 10px; }
    .sig-bars i:nth-child(4) { height: 12px; }
    .sig-bars i.on {
      background: var(--accent);
      box-shadow: 0 0 5px var(--accent-dim);
    }
    .hud-frame {
      position: relative;
    }
    .hud-frame::before,
    .hud-frame::after {
      content: "";
      position: absolute;
      width: 9px;
      height: 9px;
      pointer-events: none;
      border-color: var(--accent);
      opacity: 0.55;
    }
    .hud-frame::before {
      bottom: -1px;
      left: -1px;
      border-bottom: 2px solid var(--accent);
      border-left: 2px solid var(--accent);
    }
    .hud-frame::after {
      bottom: -1px;
      right: -1px;
      border-bottom: 2px solid var(--accent);
      border-right: 2px solid var(--accent);
    }
    .signals-list {
      list-style: none;
      display: flex;
      flex-direction: column;
      gap: 0.32rem;
      font-size: 0.82rem;
    }
    .signals-list a { color: var(--link); text-decoration: none; overflow-wrap: break-word; }
    .signals-list a:hover { text-decoration: underline; }
    .sig-outlet { color: var(--text); font-weight: 600; }
    .tax-term {
      border-bottom: 1px dotted var(--cyan);
      color: #e6f7f2;
      position: relative;
      cursor: help;
    }
    .tax-term:hover::after,
    .tax-term:focus::after {
      content: attr(data-def);
      position: absolute;
      left: 0;
      bottom: calc(100% + 6px);
      width: max-content;
      max-width: 280px;
      background: var(--inset);
      color: #e8faf4;
      border: 1px solid var(--cyan);
      padding: 0.45rem 0.65rem;
      font-size: 0.74rem;
      line-height: 1.4;
      z-index: 40;
      box-shadow: 0 8px 20px rgba(0, 0, 0, 0.6);
      pointer-events: none;
      white-space: normal;
    }
    .tags { display: flex; flex-wrap: wrap; gap: 0.4rem; margin-top: 1rem; }
    .topic-badge {
      font-size: 0.7rem;
      color: var(--accent);
      background: var(--accent-dim);
      border: 1px solid var(--border-bright);
      padding: 0.12rem 0.45rem;
      text-decoration: none;
    }
    .share-row {
      display: flex;
      flex-wrap: wrap;
      gap: 0.5rem;
      margin-top: 1.2rem;
      padding-top: 1rem;
      border-top: 1px dashed var(--border);
    }
    .subscribe-box {
      margin-top: 1.25rem;
      background: var(--surface);
      border: 1px solid var(--border-bright);
      border-left: 3px solid var(--accent);
      padding: 1rem 1.2rem;
    }
    .subscribe-head {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 0.4rem;
      margin-bottom: 0.4rem;
    }
    .subscribe-kicker {
      font-size: 0.72rem;
      text-transform: uppercase;
      letter-spacing: 0.1em;
      color: var(--accent);
      font-weight: 700;
    }
    .subscribe-note { font-size: 0.71rem; color: var(--text-muted); }
    .subscribe-desc { font-size: 0.8rem; color: var(--text); margin-bottom: 0.7rem; }
    .subscribe-form { display: flex; flex-wrap: wrap; gap: 0.5rem; align-items: center; }
    .subscribe-hp { position: absolute; left: -9999px; width: 1px; height: 1px; opacity: 0; pointer-events: none; }
    .subscribe-input {
      flex: 1 1 220px;
      background: var(--bg);
      color: var(--text);
      border: 1px solid var(--border-bright);
      font-family: var(--mono);
      font-size: 0.8rem;
      padding: 0.48rem 0.7rem;
    }
    .subscribe-input:focus { outline: none; border-color: var(--accent); }
    .subscribe-submit {
      background: var(--accent-dim);
      color: var(--accent);
      border: 1px solid var(--accent);
      font-family: var(--mono);
      font-size: 0.74rem;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.06em;
      padding: 0.5rem 0.9rem;
      cursor: pointer;
    }
    .subscribe-submit:hover { background: rgba(69, 230, 168, 0.22); }
    .subscribe-submit:disabled { opacity: 0.55; cursor: wait; }
    .subscribe-status { margin-top: 0.45rem; font-size: 0.74rem; min-height: 1.1em; color: var(--text-muted); }
    .subscribe-status.ok { color: var(--accent); }
    .subscribe-status.err { color: var(--inference); }
    .related-panel {
      margin-top: 1.25rem;
      background: var(--surface);
      border: 1px solid var(--border);
      padding: 1rem 1.2rem;
    }
    .related-heading {
      font-size: 0.72rem;
      text-transform: uppercase;
      letter-spacing: 0.1em;
      color: var(--cyan);
      font-weight: 700;
      margin-bottom: 0.65rem;
    }
    .related-list {
      list-style: none;
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
      gap: 0.65rem;
    }
    .related-list a {
      display: flex;
      flex-direction: column;
      gap: 0.25rem;
      height: 100%;
      background: var(--surface-alt);
      border: 1px solid var(--border);
      padding: 0.65rem 0.8rem;
      text-decoration: none;
      color: var(--text);
      font-size: 0.78rem;
    }
    .related-list a:hover { border-color: var(--cyan); }
    .related-meta { font-size: 0.69rem; color: var(--text-muted); }
    .related-code { color: var(--accent); font-weight: 700; }
    .related-title { color: var(--heading); line-height: 1.38; }
    .pager {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 0.75rem;
      margin-top: 1.25rem;
    }
    .pager a {
      background: var(--surface);
      border: 1px solid var(--border);
      padding: 0.75rem 0.9rem;
      text-decoration: none;
      color: var(--text);
      font-size: 0.78rem;
      display: flex;
      flex-direction: column;
      gap: 0.25rem;
    }
    .pager a:hover { border-color: var(--accent); }
    .pager .pager-dir { font-size: 0.68rem; color: var(--accent); text-transform: uppercase; letter-spacing: 0.08em; }
    .pager .pager-next { text-align: right; }
    .footer {
      margin-top: 2rem;
      padding-top: 0.9rem;
      border-top: 1px solid var(--border);
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      gap: 0.5rem;
      font-size: 0.75rem;
      color: var(--text-muted);
    }
    .footer a { color: var(--accent); text-decoration: none; }
    @media (max-width: 640px) {
      body { padding: 1rem 0.65rem 2.5rem; }
      .card { padding: 1.15rem 1rem; }
      .pager { grid-template-columns: 1fr; }
      .pager .pager-next { text-align: left; }
      .tax-term:hover::after,
      .tax-term:focus::after {
        position: fixed;
        left: 50%;
        transform: translateX(-50%);
        bottom: 1rem;
        width: min(320px, calc(100vw - 2rem));
        max-width: calc(100vw - 2rem);
      }
    }
    @media print {
      body { background: #fff !important; color: #111 !important; padding: 0; }
      .topbar, .share-row, .subscribe-box, .related-panel, .pager, .skip-link { display: none !important; }
      .card { border: 1px solid #999; box-shadow: none; background: #fff; color: #111; }
      h1, .intercept-para, .sig-outlet { color: #111 !important; }
      .inference-para { background: #f5f5f5; border-left-color: #333; }
      .inference-tag, .log-id { color: #111; background: #eee; border-color: #999; }
      a { color: #111 !important; }
    }
  </style>
</head>
<body>
  <a class="skip-link" href="#entry-content">Skip to dossier</a>
  <main class="shell">
    <nav class="topbar" aria-label="Archive navigation">
      <a class="brand" href="../"><img src="/logo.svg" alt="" class="brand-logo" width="24" height="24" aria-hidden="true"><span>DIRECTIVE 88-ALPHA // SOL-3 ARCHIVE</span></a>
      <div class="top-actions">
        <a class="btn" href="../?entry={{ENTRY_ID_ENC}}">Open in Archive</a>
        <a class="btn" href="/directorate">Directorate</a>
        <a class="btn" href="/rss">RSS Feed</a>
        <a class="btn" href="../">All Records</a>
      </div>
    </nav>

    <article id="entry-content" class="card hud-frame kind-{{ENTRY_KIND}}">
      <header class="meta">
        <div class="meta-left">
          <span class="log-id">{{ENTRY_ID}}</span>
          <span class="badge">{{KIND_LABEL}}</span>
          {{STATUS_HTML}}
        </div>
        <time class="log-time" datetime="{{ENTRY_DATE}}">{{DATE_RANGE}}</time>
      </header>
      <div class="context">{{CONTEXT_LINE}}</div>
      <h1>{{ENTRY_TITLE}}</h1>
      <div class="body">
        {{BODY_HTML}}
        {{SIGNALS_HTML}}
      </div>
      {{TOPICS_HTML}}
      <div class="share-row">
        <button type="button" id="copy-quote-btn" class="btn">Copy Quote</button>
        <button type="button" id="download-card-btn" class="btn">Card PNG</button>
        <button type="button" id="copy-link-btn" class="btn">Copy Permalink</button>
        <a class="btn" href="../?epoch={{EPOCH_KEY_ENC}}">Browse {{EPOCH_LABEL}}</a>
      </div>
    </article>

    <section class="subscribe-box" aria-label="Weekly Observer Internal Log Email Signup">
      <div class="subscribe-head">
        <span class="subscribe-kicker">Weekly Email Dispatch</span>
        <span class="subscribe-note">Sundays 18:00 UTC · Free · Zero Trackers</span>
      </div>
      <p class="subscribe-desc">Receive the weekly <strong>Observer Internal Log</strong> and top verified Sol-3 intercepts directly in your inbox.</p>
      <form id="entry-subscribe-form" class="subscribe-form" novalidate>
        <input type="text" name="website" id="entry-subscribe-hp" class="subscribe-hp" tabindex="-1" autocomplete="off" aria-hidden="true">
        <input type="email" id="entry-subscribe-email" class="subscribe-input" placeholder="operator@domain.com" required autocomplete="email" aria-label="Email address for weekly Observer Internal Log">
        <button type="submit" id="entry-subscribe-submit" class="subscribe-submit">Subscribe Free</button>
      </form>
      <div id="entry-subscribe-status" class="subscribe-status" aria-live="polite"></div>
    </section>

    {{RELATED_HTML}}

    <nav class="pager" aria-label="Adjacent archive records">
      {{PREV_LINK}}
      {{NEXT_LINK}}
    </nav>

    <footer class="footer">
      <span>&copy; {{MAX_YEAR}} DIRECTIVE 88-ALPHA // OBSERVER UNIT 11-GAMMA</span>
      <span><a href="../">Full Archive (2019–Present)</a> · <a href="/directorate">Directorate Briefings</a> · <a href="/rss">RSS 2.0</a> · <a href="https://github.com/directive88/directive-88-alpha-v3/blob/main/LICENSE" target="_blank" rel="noopener noreferrer">MIT Licence</a></span>
    </footer>
  </main>

  <script>
    (function () {
      try {
        const raw = window.localStorage.getItem("d88_reader_prefs");
        if (raw) {
          const p = JSON.parse(raw);
          if (p.theme && ["phosphor", "amber", "slate", "violet", "dark", "manual"].includes(p.theme)) {
            document.documentElement.dataset.theme = p.theme;
          }
          if (p.size === "large") document.body.classList.add("text-large");
          if (p.font === "sans") document.body.classList.add("font-sans");
          if (p.scan === "off" || p.theme === "manual") document.body.classList.add("no-scanlines");
        }
      } catch (_) {}

      const linkBtn = document.getElementById("copy-link-btn");
      const quoteBtn = document.getElementById("copy-quote-btn");
      const cardBtn = document.getElementById("download-card-btn");
      const canonical = {{CANONICAL_JSON}};
      const quoteText = {{QUOTE_JSON}};
      const cardData = {{CARD_DATA_JSON}};

      function copyStr(val, btn, label) {
        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(val).catch(() => {});
        }
        const orig = btn.textContent;
        btn.textContent = label;
        setTimeout(() => { btn.textContent = orig; }, 1400);
      }

      function wrapLines(ctx, text, maxWidth, maxLines) {
        const words = String(text || "").replace(/\s+/g, " ").trim().split(" ");
        const lines = [];
        let cur = "";
        for (const w of words) {
          const next = cur ? cur + " " + w : w;
          if (ctx.measureText(next).width > maxWidth && cur) {
            lines.push(cur);
            cur = w;
            if (lines.length >= maxLines) break;
          } else {
            cur = next;
          }
        }
        if (cur && lines.length < maxLines) {
          lines.push(cur);
        } else if (lines.length === maxLines && words.length > 0) {
          const last = lines[maxLines - 1];
          lines[maxLines - 1] = last.length > 3 ? last.replace(/[.,;:\s]+$/, "") + "..." : last;
        }
        return lines;
      }

      function downloadCardPng(entry) {
        const W = 1200, H = 675, pad = 44;
        const canvas = document.createElement("canvas");
        canvas.width = W; canvas.height = H;
        const ctx = canvas.getContext("2d");
        if (!ctx) return;
        const isInternal = entry.kind === "internal_log";
        const accent = isInternal ? "#f2c14e" : "#45e6a8";
        ctx.fillStyle = "#070b0a";
        ctx.fillRect(0, 0, W, H);
        ctx.strokeStyle = "rgba(69, 230, 168, 0.06)";
        ctx.lineWidth = 1;
        for (let x = 0; x < W; x += 40) { ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, H); ctx.stroke(); }
        for (let y = 0; y < H; y += 40) { ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke(); }
        ctx.fillStyle = "#0c1412";
        ctx.fillRect(pad, pad, W - pad * 2, H - pad * 2);
        ctx.strokeStyle = isInternal ? "rgba(242, 193, 78, 0.55)" : "#2e6052";
        ctx.lineWidth = 2;
        ctx.strokeRect(pad, pad, W - pad * 2, H - pad * 2);
        ctx.fillStyle = accent;
        ctx.fillRect(pad, pad, W - pad * 2, 5);
        const mono = '"Cascadia Code", "JetBrains Mono", Consolas, monospace';
        const innerX = pad + 42, innerW = W - (pad + 42) * 2;
        ctx.fillStyle = accent;
        ctx.beginPath(); ctx.arc(innerX + 6, pad + 44, 6, 0, Math.PI * 2); ctx.fill();
        ctx.font = `700 18px ${mono}`;
        ctx.fillText(isInternal ? "DIRECTIVE 88-ALPHA // OBSERVER INTERNAL LOG" : "DIRECTIVE 88-ALPHA // ORBITAL INTERCEPT", innerX + 22, pad + 50);
        ctx.font = `600 18px ${mono}`;
        ctx.fillStyle = "#84a498";
        const dStr = String(entry.date_range || "");
        ctx.fillText(dStr, W - pad - 42 - ctx.measureText(dStr).width, pad + 50);
        const idText = `[${entry.id}]`;
        ctx.font = `700 20px ${mono}`;
        const idW = ctx.measureText(idText).width + 22;
        ctx.fillStyle = isInternal ? "rgba(242, 193, 78, 0.14)" : "rgba(69, 230, 168, 0.14)";
        ctx.fillRect(innerX, pad + 72, idW, 34);
        ctx.strokeStyle = accent; ctx.lineWidth = 1;
        ctx.strokeRect(innerX, pad + 72, idW, 34);
        ctx.fillStyle = accent;
        ctx.fillText(idText, innerX + 11, pad + 96);
        ctx.font = `700 30px ${mono}`;
        ctx.fillStyle = "#f0faf6";
        let y = pad + 150;
        for (const ln of wrapLines(ctx, entry.title, innerW, 2)) { ctx.fillText(ln, innerX, y); y += 38; }
        const paras = String(entry.body || "").split(/\n\s*\n/).map((p) => p.trim()).filter(Boolean);
        const factPara = paras.find((p) => !p.startsWith("[Inference]")) || "";
        const infPara = paras.find((p) => p.startsWith("[Inference]")) || (paras.length > 1 ? paras[1] : "");
        y += 10;
        if (factPara) {
          ctx.font = `400 20px ${mono}`;
          ctx.fillStyle = "#d7e7e0";
          for (const ln of wrapLines(ctx, factPara, innerW, infPara ? 4 : 7)) { ctx.fillText(ln, innerX, y); y += 30; }
          y += 14;
        }
        if (infPara && y < H - pad - 120) {
          ctx.font = `400 19px ${mono}`;
          const maxInf = Math.max(2, Math.floor((H - pad - 105 - y) / 28));
          const infLines = wrapLines(ctx, infPara, innerW - 34, Math.min(4, maxInf));
          const boxH = infLines.length * 28 + 26;
          ctx.fillStyle = "rgba(242, 193, 78, 0.08)";
          ctx.fillRect(innerX, y - 20, innerW, boxH);
          ctx.fillStyle = "#f2c14e";
          ctx.fillRect(innerX, y - 20, 4, boxH);
          ctx.fillStyle = "#f4e6c2";
          let iy = y + 8;
          for (const ln of infLines) { ctx.fillText(ln, innerX + 20, iy); iy += 28; }
        }
        const footY = H - pad - 30;
        ctx.strokeStyle = "#1e3a32"; ctx.lineWidth = 1;
        ctx.beginPath(); ctx.moveTo(innerX, footY - 26); ctx.lineTo(W - pad - 42, footY - 26); ctx.stroke();
        ctx.font = `600 17px ${mono}`;
        ctx.fillStyle = "#45e6a8";
        ctx.fillText("directive88.org", innerX, footY);
        ctx.fillStyle = "#84a498";
        const rightFoot = "OBSERVER UNIT 11-GAMMA // SOL-3 ARCHIVE";
        ctx.fillText(rightFoot, W - pad - 42 - ctx.measureText(rightFoot).width, footY);
        const link = document.createElement("a");
        link.download = `directive-88-${entry.id.replace(/[^a-zA-Z0-9._-]/g, "_")}.png`;
        link.href = canvas.toDataURL("image/png");
        link.click();
      }

      if (linkBtn) linkBtn.addEventListener("click", () => copyStr(canonical, linkBtn, "Copied!"));
      if (quoteBtn) quoteBtn.addEventListener("click", () => copyStr(quoteText, quoteBtn, "Quoted!"));
      if (cardBtn) cardBtn.addEventListener("click", () => {
        downloadCardPng(cardData);
        const orig = cardBtn.textContent;
        cardBtn.textContent = "Saved!";
        setTimeout(() => { cardBtn.textContent = orig; }, 1400);
      });

      try {
        const eid = cardData && cardData.id;
        if (eid && !navigator.webdriver && document.visibilityState !== "prerender" && window.location.protocol.startsWith("http")) {
          const sk = "d88_v_" + eid;
          if (!window.sessionStorage.getItem(sk)) {
            window.setTimeout(() => {
              try {
                if (document.visibilityState !== "visible" || window.sessionStorage.getItem(sk)) return;
                window.sessionStorage.setItem(sk, "1");
                fetch("/api/views", {
                  method: "POST",
                  headers: { "Content-Type": "application/json" },
                  body: JSON.stringify({ id: eid }),
                  keepalive: true,
                }).catch(() => {});
              } catch (_) {}
            }, 1500);
          }
        }
      } catch (_) {}

      const subForm = document.getElementById("entry-subscribe-form");
      const subEmail = document.getElementById("entry-subscribe-email");
      const subHp = document.getElementById("entry-subscribe-hp");
      const subBtn = document.getElementById("entry-subscribe-submit");
      const subStatus = document.getElementById("entry-subscribe-status");
      if (subForm && subEmail && subBtn && subStatus) {
        subForm.addEventListener("submit", async (ev) => {
          ev.preventDefault();
          const email = subEmail.value.trim();
          if (!email || !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email)) {
            subStatus.className = "subscribe-status err";
            subStatus.textContent = "ERROR // Please enter a valid email address.";
            return;
          }
          subBtn.disabled = true;
          subBtn.textContent = "Linking...";
          subStatus.className = "subscribe-status";
          subStatus.textContent = "Transmitting orbital relay registration...";
          try {
            const resp = await fetch("/api/subscribe", {
              method: "POST",
              headers: { "Content-Type": "application/json" },
              body: JSON.stringify({ email, website: subHp ? subHp.value : "", source: "entry" }),
            });
            const data = await resp.json().catch(() => ({}));
            if (resp.ok && data.ok) {
              subStatus.className = "subscribe-status ok";
              subStatus.textContent = data.message || "Uplink confirmed. Weekly transmissions queued.";
              subEmail.value = "";
            } else {
              subStatus.className = "subscribe-status err";
              subStatus.textContent = data.error || "Transmission rejected. Please try again.";
            }
          } catch (_) {
            subStatus.className = "subscribe-status err";
            subStatus.textContent = "Relay unreachable. Please try again shortly.";
          } finally {
            subBtn.disabled = false;
            subBtn.textContent = "Subscribe Free";
          }
        });
      }
    })();
  </script>
</body>
</html>
"""


def _select_related_entries(
    entry: dict[str, Any],
    all_entries: list[dict[str, Any]],
    exclude_ids: set[str],
    limit: int = 3,
) -> list[dict[str, Any]]:
    """Select up to `limit` thematically related entries for cross-linking."""
    topics = set(entry.get("topics") or [])
    scored: list[tuple[int, str, dict[str, Any]]] = []
    for cand in all_entries:
        cid = str(cand.get("id", ""))
        if cid in exclude_ids or cand.get("kind") == "protocol":
            continue
        shared_topics = len(topics.intersection(cand.get("topics") or []))
        score = shared_topics * 2
        if score <= 0:
            continue
        if cand.get("epoch_key") != entry.get("epoch_key"):
            score += 1  # Light bonus for cross-epoch archive discovery
        scored.append((score, str(cand.get("sort_key", "")), cand))
    scored.sort(key=lambda item: (item[0], item[1]), reverse=True)
    return [item[2] for item in scored[:limit]]


def render_entry_pages(
    archive_index: dict[str, Any],
    entry_dir: Path,
) -> int:
    """Generate standalone SEO-optimised static HTML pages at site/entry/<id>.html."""
    entry_dir.mkdir(parents=True, exist_ok=True)
    entries = archive_index.get("entries", [])
    epochs_by_key = {ep["key"]: ep.get("label", ep["key"]) for ep in archive_index.get("epochs", [])}
    kind_labels = {
        "live": "Field Intercept · Live",
        "historical": "Field Intercept · Archive",
        "daily_digest": "Daily Planetary Digest",
        "internal_log": "Observer Internal Log",
        "protocol": "Founding Protocol",
    }

    written_names: set[str] = set()
    for idx, entry in enumerate(entries):
        entry_id = str(entry["id"])
        slug = entry_slug(entry_id)
        filename = f"{slug}.html"
        written_names.add(filename)

        kind = str(entry.get("kind", "historical"))
        kind_label = kind_labels.get(kind, "Field Intercept")
        title = str(entry.get("title", entry_id))
        body_raw = str(entry.get("body", "")).strip()
        date_str = str(entry.get("date", ""))
        date_range = str(entry.get("date_range", date_str))
        sort_key = str(entry.get("sort_key", ""))
        published_iso = (
            sort_key
            if re.match(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$", sort_key)
            else f"{date_str}T12:00:00Z"
        )
        canonical_url = entry_permalink_url(entry_id)

        compact_desc = re.sub(r"\s+", " ", body_raw).strip()
        if len(compact_desc) > 158:
            compact_desc = compact_desc[:155].rsplit(" ", 1)[0].rstrip(",;:") + "..."

        paras = [p.strip() for p in re.split(r"\n\s*\n", body_raw) if p.strip()]
        inf_para = next((p for p in paras if p.startswith("[Inference]")), paras[0] if paras else "")
        if len(inf_para) > 220:
            snippet = inf_para[:217].rsplit(" ", 1)[0].rstrip(".,;: ") + "..."
        else:
            snippet = inf_para
        quote_text = f"[{entry_id}] {title}\n\n{snippet}\n\n{canonical_url}"

        status_html = ""
        if entry.get("status"):
            status_html = f'<span class="status-pill">Status: {html.escape(str(entry["status"]))}</span>'

        ctx = html.escape(str(entry.get("epoch_title", "")))
        if entry.get("month_heading"):
            ctx = f"{ctx} // {html.escape(str(entry['month_heading']))}"

        body_html = format_intercept_body_html(body_raw, enable_tooltips=True)
        signals_html = ""
        if entry.get("signals"):
            sig_items = []
            for sig in entry["signals"]:
                outlet = html.escape(str(sig.get("outlet", "")))
                url = clean_signal_url(str(sig.get("url", "")))
                if url:
                    safe_url = html.escape(url, quote=True)
                    safe_disp = html.escape(display_signal_url(url))
                    sig_items.append(
                        f'<li><span class="sig-outlet">{outlet}</span>: '
                        f'<a href="{safe_url}" target="_blank" rel="noopener noreferrer">{safe_disp}</a></li>'
                    )
                else:
                    sig_items.append(f"<li>{outlet}</li>")
            signals_html = (
                f'<div class="signals-block">{render_signals_heading(len(sig_items))}'
                f'<ul class="signals-list">{"".join(sig_items)}</ul></div>'
            )

        badge_bits: list[str] = []
        for tp in entry.get("topics") or []:
            badge_bits.append(
                f'<a class="topic-badge" href="../?topic={html.escape(urllib.parse.quote(str(tp)), quote=True)}">{html.escape(str(tp))}</a>'
            )
        topics_html = f'<div class="tags">{"".join(badge_bits)}</div>' if badge_bits else ""

        exclude_ids = {entry_id}
        # entries are sorted newest-first: idx + 1 is chronologically older, idx - 1 is newer
        if idx + 1 < len(entries):
            older = entries[idx + 1]
            exclude_ids.add(str(older["id"]))
            prev_link = (
                f'<a href="/entry/{html.escape(entry_slug(older["id"]))}">'
                f'<span class="pager-dir">← Earlier Record ({html.escape(str(older["id"]))})</span>'
                f'<span>{html.escape(str(older["title"]))}</span></a>'
            )
        else:
            prev_link = "<div></div>"

        if idx - 1 >= 0:
            newer = entries[idx - 1]
            exclude_ids.add(str(newer["id"]))
            next_link = (
                f'<a class="pager-next" href="/entry/{html.escape(entry_slug(newer["id"]))}">'
                f'<span class="pager-dir">Newer Record ({html.escape(str(newer["id"]))}) →</span>'
                f'<span>{html.escape(str(newer["title"]))}</span></a>'
            )
        else:
            next_link = "<div></div>"

        related_entries = _select_related_entries(entry, entries, exclude_ids, limit=3)
        if related_entries:
            rel_items = "".join(
                f'<li><a href="/entry/{html.escape(entry_slug(rel["id"]))}">'
                f'<span class="related-meta"><span class="related-code">[{html.escape(str(rel["id"]))}]</span> · {html.escape(str(rel.get("date", "")))}</span>'
                f'<span class="related-title">{html.escape(str(rel.get("title", rel["id"])))}</span></a></li>'
                for rel in related_entries
            )
            related_html = (
                '<section class="related-panel" aria-label="Related Archive Records">'
                '<div class="related-heading">Related Orbital Records</div>'
                f'<ul class="related-list">{rel_items}</ul></section>'
            )
        else:
            related_html = ""

        epoch_key = str(entry.get("epoch_key", "VII"))
        epoch_label = epochs_by_key.get(epoch_key, f"Epoch {epoch_key}")

        json_ld = json.dumps(
            {
                "@context": "https://schema.org",
                "@graph": [
                    {
                        "@type": "NewsArticle",
                        "headline": title,
                        "datePublished": published_iso,
                        "dateModified": published_iso,
                        "description": compact_desc,
                        "mainEntityOfPage": canonical_url,
                        "image": [f"{SITE_URL}/og-card.jpg"],
                        "inLanguage": "en-AU",
                        "author": {"@type": "Organization", "name": "Observer Unit 11-Gamma (Directive 88-Alpha)"},
                        "publisher": {
                            "@type": "Organization",
                            "name": "Directive 88-Alpha",
                            "url": f"{SITE_URL}/",
                            "logo": {
                                "@type": "ImageObject",
                                "url": f"{SITE_URL}/logo-512.png",
                                "width": 512,
                                "height": 512,
                            },
                        },
                    },
                    {
                        "@type": "BreadcrumbList",
                        "itemListElement": [
                            {
                                "@type": "ListItem",
                                "position": 1,
                                "name": "Home",
                                "item": f"{SITE_URL}/",
                            },
                            {
                                "@type": "ListItem",
                                "position": 2,
                                "name": epoch_label,
                                "item": f"{SITE_URL}/?epoch={urllib.request.quote(epoch_key)}",
                            },
                            {
                                "@type": "ListItem",
                                "position": 3,
                                "name": title,
                                "item": canonical_url,
                            },
                        ],
                    },
                ],
            },
            ensure_ascii=False,
        ).replace("</", "<\\/")

        card_data_json = json.dumps(
            {
                "id": entry_id,
                "kind": kind,
                "title": title,
                "date_range": date_range,
                "body": body_raw,
            },
            ensure_ascii=False,
        ).replace("</", "<\\/")

        page = (
            ENTRY_PAGE_TEMPLATE.replace("{{PAGE_TITLE}}", html.escape(f"{title} · Directive 88-Alpha"))
            .replace("{{OG_TITLE}}", html.escape(title))
            .replace("{{META_DESCRIPTION}}", html.escape(compact_desc, quote=True))
            .replace("{{CANONICAL_URL}}", html.escape(canonical_url, quote=True))
            .replace("{{PUBLISHED_ISO}}", html.escape(published_iso, quote=True))
            .replace("{{JSON_LD}}", json_ld)
            .replace("{{ENTRY_ID}}", html.escape(entry_id))
            .replace("{{ENTRY_ID_ENC}}", html.escape(urllib.request.quote(entry_id), quote=True))
            .replace("{{ENTRY_KIND}}", html.escape(kind))
            .replace("{{KIND_LABEL}}", html.escape(kind_label))
            .replace("{{STATUS_HTML}}", status_html)
            .replace("{{ENTRY_DATE}}", html.escape(date_str))
            .replace("{{DATE_RANGE}}", html.escape(date_range))
            .replace("{{CONTEXT_LINE}}", ctx)
            .replace("{{ENTRY_TITLE}}", html.escape(title))
            .replace("{{BODY_HTML}}", body_html)
            .replace("{{SIGNALS_HTML}}", signals_html)
            .replace("{{TOPICS_HTML}}", topics_html)
            .replace("{{EPOCH_KEY_ENC}}", html.escape(urllib.request.quote(epoch_key), quote=True))
            .replace("{{EPOCH_LABEL}}", html.escape(epoch_label))
            .replace("{{RELATED_HTML}}", related_html)
            .replace("{{PREV_LINK}}", prev_link)
            .replace("{{NEXT_LINK}}", next_link)
            .replace("{{CANONICAL_JSON}}", json.dumps(canonical_url))
            .replace("{{QUOTE_JSON}}", json.dumps(quote_text, ensure_ascii=False).replace("</", "<\\/"))
            .replace("{{CARD_DATA_JSON}}", card_data_json)
            .replace("{{MAX_YEAR}}", str(str(archive_index.get("generated_at", ""))[:4] or datetime.now(timezone.utc).year))
        )
        (entry_dir / filename).write_text(page, encoding="utf-8")

    # Clean up stale entry files no longer present in archive_index
    for existing in entry_dir.glob("*.html"):
        if existing.name not in written_names:
            existing.unlink()

    return len(written_names)


def directorate_permalink_url(briefing_id: str) -> str:
    """Return canonical standalone URL for a Directorate Briefing dossier."""
    return f"{SITE_URL}/directorate/{entry_slug(briefing_id)}"


def _directorate_briefings_as_feed_entries(
    directorate_index: dict[str, Any] | None,
    limit: int = 6,
) -> list[dict[str, Any]]:
    """Convert recent Directorate Briefings into unified feed-item dicts for RSS and rss.html."""
    if not directorate_index:
        return []
    out: list[dict[str, Any]] = []
    for b in (directorate_index.get("briefings") or [])[:limit]:
        bid = str(b.get("briefingId", "")).strip()
        if not bid:
            continue
        bdate = str(b.get("date", "")).strip() or datetime.now(timezone.utc).strftime("%Y-%m-%d")
        cycle = str(b.get("cycle", bid)).strip()
        thesis = str(b.get("thesis", "")).strip()
        sec1 = str((b.get("content") or {}).get("speciesAssessment", "")).strip()
        first_para = sec1.split("\n\n")[0].strip() if sec1 else ""
        body_parts = [p for p in (thesis, first_para) if p]
        out.append(
            {
                "id": bid,
                "kind": "directorate",
                "title": str(b.get("title", bid)),
                "date": bdate,
                "date_range": f"{cycle} · Filed {bdate}",
                "epoch_title": "Homeworld Directorate // High-Clearance Synthesis",
                "sort_key": f"{bdate}T23:59:00Z",
                "body": "\n\n".join(body_parts),
                "signals": [],
                "topics": ["Directorate Briefing"],
                "permalink": directorate_permalink_url(bid),
                "relative_link": f"/directorate/{entry_slug(bid)}",
            }
        )
    return out


def build_rss_feed(
    archive_index: dict[str, Any],
    output_path: Path,
    max_items: int = 50,
    directorate_index: dict[str, Any] | None = None,
) -> None:
    """Generate a clean, standards-compliant RSS 2.0 XML feed at site/feed.xml."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    generated_dt = datetime.fromisoformat(archive_index["generated_at"].replace("Z", "+00:00"))
    last_build = format_datetime(generated_dt)

    dir_entries = _directorate_briefings_as_feed_entries(directorate_index, limit=3)
    base_limit = max(0, max_items - len(dir_entries))
    base_entries = [
        e for e in archive_index.get("entries", [])
        if e.get("kind") in ("live", "daily_digest", "internal_log", "historical")
    ][:base_limit]
    feed_entries = sorted(
        base_entries + dir_entries,
        key=lambda e: str(e.get("sort_key") or f"{e.get('date', '')}T12:00:00Z"),
        reverse=True,
    )

    items_xml: list[str] = []
    for entry in feed_entries:
        entry_id = str(entry["id"])
        link = str(entry.get("permalink") or entry_permalink_url(entry_id))
        title = f"[{entry_id}] {entry['title']}"
        sort_key = str(entry.get("sort_key", ""))
        if re.match(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$", sort_key):
            pub_dt = datetime.fromisoformat(sort_key.replace("Z", "+00:00"))
        else:
            pub_dt = datetime.fromisoformat(f"{entry['date']}T12:00:00+00:00")
        pub_rfc = format_datetime(pub_dt)

        desc_parts = [str(entry.get("body", ""))]
        if entry.get("signals"):
            sig_lines = "\n".join(
                f"- {s['outlet']}: {s['url']}" if s.get("url") else f"- {s['outlet']}"
                for s in entry["signals"]
            )
            desc_parts.append(f"Verified Signals:\n{sig_lines}")
        description = "\n\n".join(desc_parts)

        categories = "\n".join(
            f"      <category>{xml_escape(cat)}</category>"
            for cat in (entry.get("topics") or [])
        )
        items_xml.append(
            f"""    <item>
      <title>{xml_escape(title)}</title>
      <link>{xml_escape(link)}</link>
      <guid isPermaLink="true">{xml_escape(link)}</guid>
      <pubDate>{xml_escape(pub_rfc)}</pubDate>
{categories}
      <description>{xml_escape(description)}</description>
    </item>"""
        )

    rss_xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <title>Directive 88-Alpha · Global News Archive</title>
    <link>{SITE_URL}/</link>
    <atom:link href="{SITE_URL}/feed.xml" rel="self" type="application/rss+xml" />
    <description>Independent, ad-free global news archive from December 2019 to present, distilling daily world events into verified facts and clinical analysis.</description>
    <language>en-au</language>
    <copyright>Copyright {generated_dt.year} Directive 88-Alpha</copyright>
    <image>
      <url>{SITE_URL}/logo-512.png</url>
      <title>Directive 88-Alpha</title>
      <link>{SITE_URL}/</link>
    </image>
    <lastBuildDate>{xml_escape(last_build)}</lastBuildDate>
{chr(10).join(items_xml)}
  </channel>
</rss>
"""
    output_path.write_text(rss_xml, encoding="utf-8")


def render_rss_page(
    archive_index: dict[str, Any],
    output_path: Path,
    max_items: int = 50,
    directorate_index: dict[str, Any] | None = None,
) -> None:
    """Render a browser-friendly styled RSS landing page at site/rss.html matching the main terminal UI."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    kind_labels = {
        "live": "Field Intercept · Live",
        "historical": "Field Intercept · Archive",
        "daily_digest": "Daily Planetary Digest",
        "internal_log": "Observer Internal Log",
        "directorate": "Directorate Briefing",
        "protocol": "Founding Protocol",
    }

    dir_entries = _directorate_briefings_as_feed_entries(directorate_index, limit=3)
    base_limit = max(0, max_items - len(dir_entries))
    base_entries = [
        e for e in archive_index.get("entries", [])
        if e.get("kind") in ("live", "daily_digest", "internal_log", "historical")
    ][:base_limit]
    feed_entries = sorted(
        base_entries + dir_entries,
        key=lambda e: str(e.get("sort_key") or f"{e.get('date', '')}T12:00:00Z"),
        reverse=True,
    )

    cards: list[str] = []
    for entry in feed_entries:
        entry_id = str(entry["id"])
        kind = str(entry.get("kind", "historical"))
        kind_label = kind_labels.get(kind, "Field Intercept")
        link = html.escape(str(entry.get("relative_link") or f"/entry/{entry_slug(entry_id)}"), quote=True)
        date_range = html.escape(str(entry.get("date_range", entry.get("date", ""))))
        ctx = html.escape(str(entry.get("epoch_title", "")))
        if entry.get("month_heading"):
            ctx = f"{ctx} // {html.escape(str(entry['month_heading']))}"

        status_html = ""
        if entry.get("status"):
            status_html = f'<span class="status-pill">Status: {html.escape(str(entry["status"]))}</span>'

        body_html = format_intercept_body_html(str(entry.get("body", "")), enable_tooltips=True)
        signals_html = ""
        if entry.get("signals"):
            sig_items = []
            for sig in entry["signals"]:
                outlet = html.escape(str(sig.get("outlet", "")))
                url = clean_signal_url(str(sig.get("url", "")))
                if url:
                    safe_url = html.escape(url, quote=True)
                    safe_disp = html.escape(display_signal_url(url))
                    sig_items.append(
                        f'<li><span class="sig-outlet">{outlet}</span>: '
                        f'<a href="{safe_url}" target="_blank" rel="noopener noreferrer">{safe_disp}</a></li>'
                    )
                else:
                    sig_items.append(f"<li>{outlet}</li>")
            signals_html = (
                f'<div class="signals-block">{render_signals_heading(len(sig_items))}'
                f'<ul class="signals-list">{"".join(sig_items)}</ul></div>'
            )

        rss_badges: list[str] = []
        for tp in entry.get("topics") or []:
            if tp == "Directorate Briefing":
                rss_badges.append('<a class="topic-badge" href="/directorate">Directorate Briefing</a>')
            else:
                rss_badges.append(
                    f'<a class="topic-badge" href="./?topic={html.escape(urllib.parse.quote(str(tp)), quote=True)}">{html.escape(str(tp))}</a>'
                )
        topics_html = f'<div class="card-tags">{"".join(rss_badges)}</div>' if rss_badges else ""

        cards.append(
            f"""      <article class="intercept-card kind-{html.escape(kind)}">
        <header class="card-meta">
          <div class="meta-left">
            <a class="log-id" href="{link}">{html.escape(entry_id)}</a>
            <span class="kind-badge">{html.escape(kind_label)}</span>
            {status_html}
          </div>
          <time class="log-time">{date_range}</time>
        </header>
        <div class="card-context">{ctx}</div>
        <h2 class="card-title"><a href="{link}">{html.escape(str(entry["title"]))}</a></h2>
        <div class="card-body">
          {body_html}
          {signals_html}
        </div>
        {topics_html}
      </article>"""
        )

    last_sync = format_utc_timestamp(str(archive_index.get("generated_at", "")))
    max_year = str(archive_index.get("generated_at", ""))[:4] or str(datetime.now(timezone.utc).year)
    page = (
        RSS_PAGE_TEMPLATE.replace("{{FEED_URL}}", f"{SITE_URL}/feed.xml")
        .replace("{{LAST_SYNC}}", html.escape(last_sync))
        .replace("{{ITEM_COUNT}}", str(len(feed_entries)))
        .replace("{{RSS_CARDS}}", "\n".join(cards))
        .replace("{{MAX_YEAR}}", html.escape(max_year))
    )
    output_path.write_text(page, encoding="utf-8")


DIRECTORATE_PAGE_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en-AU">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="theme-color" content="#070b0a">
  <title>Directorate · Directive 88-Alpha</title>
  <meta name="description" content="Periodic strategic synthesis dossiers analysing global trends, institutional shifts, and archive telemetry across the Directive 88-Alpha record.">
  <meta name="robots" content="max-image-preview:large">
  <meta property="og:site_name" content="Directive 88-Alpha">
  <meta property="og:title" content="Directorate Briefings · Directive 88-Alpha">
  <meta property="og:description" content="Periodic strategic synthesis dossiers analysing global trends, institutional shifts, and archive telemetry across the Directive 88-Alpha record.">
  <meta property="og:type" content="website">
  <meta property="og:url" content="https://directive88.org/directorate">
  <meta property="og:image" content="https://directive88.org/og-card.jpg">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:image" content="https://directive88.org/og-card.jpg">
  <link rel="canonical" href="https://directive88.org/directorate">
  <link rel="alternate" type="application/rss+xml" title="Directive 88-Alpha Global News Feed" href="./feed.xml">
  <link rel="icon" href="/favicon.ico" sizes="32x32">
  <link rel="icon" type="image/png" sizes="32x32" href="/favicon-32x32.png">
  <link rel="icon" type="image/png" sizes="48x48" href="/favicon-48x48.png">
  <link rel="icon" type="image/png" sizes="96x96" href="/favicon-96x96.png">
  <link rel="icon" type="image/svg+xml" href="/favicon.svg">
  <link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">
  <link rel="manifest" href="/site.webmanifest">
  <script type="application/ld+json">{"@context":"https://schema.org","@graph":[{"@type":"CollectionPage","@id":"https://directive88.org/directorate","name":"Directorate Briefings","url":"https://directive88.org/directorate","description":"Periodic strategic synthesis dossiers analysing global trends, institutional shifts, and archive telemetry across the Directive 88-Alpha record.","inLanguage":"en-AU","isPartOf":{"@id":"https://directive88.org/#website"}},{"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"Home","item":"https://directive88.org/"},{"@type":"ListItem","position":2,"name":"Directorate","item":"https://directive88.org/directorate"}]}]}</script>
  <style>
    :root {
      --bg: #070b0a;
      --surface: #0c1412;
      --surface-alt: #101c19;
      --surface-hover: #142420;
      --inset: #060a09;
      --border: #1e3a32;
      --border-bright: #2e6052;
      --text: #d7e7e0;
      --text-muted: #84a498;
      --heading: #f0faf6;
      --accent: #45e6a8;
      --accent-dim: rgba(69, 230, 168, 0.12);
      --cyan: #5fd7e6;
      --cyan-dim: rgba(95, 215, 230, 0.12);
      --inference: #f2c14e;
      --inference-bg: rgba(242, 193, 78, 0.12);
      --link: #66d9ef;
      --mono: "Cascadia Code", "JetBrains Mono", "Fira Code", Consolas, "Courier New", monospace;
    }

    :root[data-theme="amber"] {
      --bg: #0c0804;
      --surface: #140e07;
      --surface-alt: #1b130a;
      --surface-hover: #24190d;
      --inset: #080502;
      --border: #3d2a14;
      --border-bright: #66461f;
      --text: #ead9be;
      --text-muted: #ad926e;
      --heading: #fff4e0;
      --accent: #ffb84d;
      --accent-dim: rgba(255, 184, 77, 0.14);
      --cyan: #f59e0b;
      --cyan-dim: rgba(245, 158, 11, 0.14);
      --inference: #ff8559;
      --inference-bg: rgba(255, 133, 89, 0.14);
      --link: #ffd080;
    }

    :root[data-theme="slate"] {
      --bg: #070a10;
      --surface: #0d121d;
      --surface-alt: #131b2b;
      --surface-hover: #192338;
      --inset: #05080d;
      --border: #20304a;
      --border-bright: #334c75;
      --text: #d6e2f5;
      --text-muted: #8ea3c7;
      --heading: #f0f6ff;
      --accent: #7dd3fc;
      --accent-dim: rgba(125, 211, 252, 0.13);
      --cyan: #a78bfa;
      --cyan-dim: rgba(167, 139, 250, 0.13);
      --inference: #fbbf24;
      --inference-bg: rgba(251, 191, 36, 0.13);
      --link: #93c5fd;
    }

    :root[data-theme="violet"] {
      --bg: #090612;
      --surface: #120d21;
      --surface-alt: #1a1230;
      --surface-hover: #241942;
      --inset: #06040d;
      --border: #332459;
      --border-bright: #583f96;
      --text: #e3dbf7;
      --text-muted: #a697cc;
      --heading: #f8f5ff;
      --accent: #c084fc;
      --accent-dim: rgba(192, 132, 252, 0.15);
      --cyan: #67e8f9;
      --cyan-dim: rgba(103, 232, 249, 0.14);
      --inference: #fbbf24;
      --inference-bg: rgba(251, 191, 36, 0.14);
      --link: #d8b4fe;
    }

    :root[data-theme="dark"] {
      --bg: #0a0a0c;
      --surface: #131317;
      --surface-alt: #1c1c22;
      --surface-hover: #25252d;
      --inset: #070709;
      --border: #2c2c35;
      --border-bright: #4b4b59;
      --text: #e4e4e9;
      --text-muted: #9e9eab;
      --heading: #ffffff;
      --accent: #e4e4e9;
      --accent-dim: rgba(228, 228, 233, 0.12);
      --cyan: #93c5fd;
      --cyan-dim: rgba(147, 197, 253, 0.13);
      --inference: #f5c249;
      --inference-bg: rgba(245, 194, 73, 0.14);
      --link: #93c5fd;
    }

    :root[data-theme="manual"] {
      --bg: #f2f3ef;
      --surface: #ffffff;
      --surface-alt: #eaede8;
      --surface-hover: #dfe4dc;
      --inset: #f6f8f5;
      --border: #c6cec8;
      --border-bright: #7d8d84;
      --text: #14201c;
      --text-muted: #42544d;
      --heading: #08120e;
      --accent: #095c3f;
      --accent-dim: rgba(9, 92, 63, 0.11);
      --cyan: #065a70;
      --cyan-dim: rgba(6, 90, 112, 0.11);
      --inference: #8a4b00;
      --inference-bg: rgba(138, 75, 0, 0.11);
      --link: #074f6b;
    }

    :root[data-theme="manual"] body {
      background-image: none !important;
      background-color: var(--bg) !important;
    }

    :root[data-theme="manual"] .station-header,
    :root[data-theme="manual"] .dossier-card,
    :root[data-theme="manual"] .dossier-reader {
      box-shadow: 0 2px 10px rgba(10, 22, 18, 0.06);
    }

    :root[data-theme="manual"] .diagnostic-section {
      background: #fdf6ea;
      border-color: #d9b87a;
    }

    :root[data-font="sans"] .dossier-prose p,
    :root[data-font="sans"] .dossier-thesis,
    :root[data-font="sans"] .station-subtitle {
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
    }

    :root[data-size="large"] .dossier-prose p {
      font-size: 1.03rem;
      line-height: 1.85;
    }

    :root[data-scanlines="off"] body::after {
      display: none !important;
    }

    * { box-sizing: border-box; margin: 0; padding: 0; }

    body {
      background: var(--bg);
      background-image: radial-gradient(circle at 20% 0%, rgba(242, 193, 78, 0.06), transparent 46%),
                        radial-gradient(circle at 82% 10%, rgba(69, 230, 168, 0.05), transparent 42%);
      color: var(--text);
      font-family: var(--mono);
      line-height: 1.65;
      min-height: 100vh;
      padding: 1.5rem 1rem 3.5rem;
      position: relative;
    }

    body::after {
      content: "";
      position: fixed;
      inset: 0;
      pointer-events: none;
      background: repeating-linear-gradient(
        0deg,
        rgba(0, 0, 0, 0) 0px,
        rgba(0, 0, 0, 0) 2px,
        rgba(0, 0, 0, 0.08) 3px
      );
      z-index: 999;
    }

    .terminal-shell {
      max-width: 1080px;
      margin: 0 auto;
    }

    .hud-frame {
      position: relative;
    }

    .hud-frame::before,
    .hud-frame::after {
      content: "";
      position: absolute;
      width: 10px;
      height: 10px;
      border-color: var(--inference);
      border-style: solid;
      pointer-events: none;
      opacity: 0.72;
    }

    .hud-frame::before {
      top: -1px;
      left: -1px;
      border-width: 2px 0 0 2px;
    }

    .hud-frame::after {
      bottom: -1px;
      right: -1px;
      border-width: 0 2px 2px 0;
    }

    .station-header {
      background: var(--surface);
      border: 1px solid var(--border-bright);
      border-top: 3px solid var(--inference);
      padding: 1.35rem 1.55rem 1.25rem;
      margin-bottom: 1.4rem;
      box-shadow: 0 12px 32px rgba(0, 0, 0, 0.36);
    }

    .status-bar {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 0.65rem;
      font-size: 0.72rem;
      letter-spacing: 0.08em;
      text-transform: uppercase;
      color: var(--inference);
      margin-bottom: 0.8rem;
    }

    .status-indicator {
      display: inline-flex;
      align-items: center;
      gap: 0.5rem;
    }

    .pulse-dot {
      width: 8px;
      height: 8px;
      border-radius: 50%;
      background: var(--inference);
      box-shadow: 0 0 10px var(--inference);
      display: inline-block;
    }

    .header-utilities {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 0.45rem;
    }

    .util-btn {
      display: inline-flex;
      align-items: center;
      gap: 0.35rem;
      font-family: var(--mono);
      font-size: 0.72rem;
      letter-spacing: 0.05em;
      text-transform: uppercase;
      color: var(--text);
      background: var(--surface-alt);
      border: 1px solid var(--border-bright);
      padding: 0.32rem 0.65rem;
      text-decoration: none;
      cursor: pointer;
      transition: border-color 0.15s ease, color 0.15s ease, background 0.15s ease;
    }

    .util-btn:hover,
    .util-btn:focus-visible {
      border-color: var(--accent);
      color: var(--accent);
      background: var(--surface-hover);
      outline: none;
    }

    .util-btn.active {
      border-color: var(--inference);
      color: var(--inference);
      background: var(--inference-bg);
    }

    .unit-callsign {
      font-size: 0.7rem;
      color: var(--text-muted);
      border: 1px solid var(--border);
      padding: 0.28rem 0.55rem;
      letter-spacing: 0.08em;
    }

    .station-brand-row {
      display: flex;
      align-items: center;
      gap: 0.75rem;
      margin-bottom: 0.55rem;
    }

    .station-logo {
      border-radius: 4px;
      border: 1px solid var(--border-bright);
      background: var(--inset);
    }

    .station-title {
      font-size: clamp(1.2rem, 2.5vw, 1.65rem);
      color: var(--heading);
      letter-spacing: 0.08em;
      font-weight: 700;
    }

    .station-subtitle {
      font-size: 0.87rem;
      color: var(--text-muted);
      max-width: 78ch;
      margin-bottom: 1rem;
    }

    .telemetry-strip {
      display: flex;
      flex-wrap: wrap;
      gap: 0.6rem 1.25rem;
      padding-top: 0.85rem;
      border-top: 1px solid var(--border);
      font-size: 0.75rem;
      color: var(--text-muted);
    }

    .telemetry-strip strong {
      color: var(--heading);
      font-weight: 600;
    }

    .section-bar {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 0.65rem;
      font-size: 0.75rem;
      letter-spacing: 0.06em;
      text-transform: uppercase;
      color: var(--text-muted);
      margin-bottom: 0.9rem;
      padding-bottom: 0.5rem;
      border-bottom: 1px solid var(--border);
    }

    .section-bar strong {
      color: var(--inference);
    }

    .dossier-list {
      display: flex;
      flex-direction: column;
      gap: 1.15rem;
    }

    .dossier-card {
      background: var(--surface);
      border: 1px solid var(--border-bright);
      border-left: 3px solid var(--inference);
      box-shadow: 0 10px 26px rgba(0, 0, 0, 0.28);
      transition: border-color 0.16s ease, background 0.16s ease;
    }

    .dossier-card.is-open {
      border-color: var(--inference);
    }

    .dossier-summary {
      padding: 1.2rem 1.35rem;
      cursor: pointer;
    }

    .dossier-summary:hover {
      background: var(--surface-alt);
    }

    .dossier-meta-row {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 0.5rem;
      margin-bottom: 0.65rem;
    }

    .dossier-badges {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 0.45rem;
    }

    .briefing-id {
      font-size: 0.74rem;
      font-weight: 700;
      letter-spacing: 0.08em;
      color: var(--inference);
      background: var(--inference-bg);
      border: 1px solid rgba(242, 193, 78, 0.42);
      padding: 0.16rem 0.52rem;
    }

    .clearance-badge {
      font-size: 0.68rem;
      letter-spacing: 0.08em;
      text-transform: uppercase;
      color: var(--cyan);
      background: var(--cyan-dim);
      border: 1px solid rgba(95, 215, 230, 0.35);
      padding: 0.16rem 0.5rem;
    }

    .cycle-label {
      font-size: 0.74rem;
      color: var(--text-muted);
      letter-spacing: 0.05em;
    }

    .dossier-title {
      font-size: clamp(1.02rem, 1.9vw, 1.24rem);
      color: var(--heading);
      line-height: 1.35;
      margin-bottom: 0.65rem;
      font-weight: 700;
    }

    .dossier-thesis {
      font-size: 0.88rem;
      color: var(--text);
      border-left: 2px solid var(--border-bright);
      padding: 0.45rem 0.75rem;
      background: var(--inset);
      margin-bottom: 0.85rem;
    }

    .dossier-thesis-label {
      font-size: 0.68rem;
      letter-spacing: 0.08em;
      text-transform: uppercase;
      color: var(--inference);
      display: block;
      margin-bottom: 0.2rem;
      font-weight: 700;
    }

    .dossier-kpi-row {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 0.65rem;
    }

    .kpi-pills {
      display: flex;
      flex-wrap: wrap;
      gap: 0.45rem;
    }

    .kpi-pill {
      font-size: 0.72rem;
      color: var(--text-muted);
      background: var(--surface-alt);
      border: 1px solid var(--border);
      padding: 0.22rem 0.55rem;
    }

    .kpi-pill strong {
      color: var(--accent);
      font-weight: 700;
    }

    .kpi-pill.drift strong {
      color: var(--inference);
    }

    .dossier-actions {
      display: flex;
      flex-wrap: wrap;
      gap: 0.45rem;
      align-items: center;
    }

    .dossier-detail {
      border-top: 1px solid var(--border-bright);
      padding: 1.35rem;
      background: var(--inset);
      display: none;
    }

    .dossier-card.is-open .dossier-detail {
      display: block;
    }

    .tx-header {
      background: var(--surface);
      border: 1px solid var(--border-bright);
      padding: 1rem 1.15rem;
      margin-bottom: 1.25rem;
    }

    .tx-header-kicker {
      font-size: 0.7rem;
      letter-spacing: 0.1em;
      text-transform: uppercase;
      color: var(--inference);
      margin-bottom: 0.65rem;
      font-weight: 700;
    }

    .tx-meta-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(175px, 1fr));
      gap: 0.65rem 1rem;
      padding-bottom: 0.85rem;
      margin-bottom: 0.85rem;
      border-bottom: 1px solid var(--border);
    }

    .tx-field-label {
      display: block;
      font-size: 0.66rem;
      letter-spacing: 0.08em;
      text-transform: uppercase;
      color: var(--text-muted);
    }

    .tx-field-val {
      font-size: 0.8rem;
      color: var(--heading);
      font-weight: 600;
    }

    .tx-metrics-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
      gap: 0.65rem;
    }

    .metric-cell {
      background: var(--surface-alt);
      border: 1px solid var(--border);
      padding: 0.55rem 0.7rem;
    }

    .metric-val {
      font-size: 0.96rem;
      color: var(--accent);
      font-weight: 700;
      margin-top: 0.15rem;
    }

    .metric-cell.drift-cell .metric-val {
      color: var(--inference);
    }

    .topic-chips {
      display: flex;
      flex-wrap: wrap;
      gap: 0.4rem;
      margin-top: 0.75rem;
    }

    .topic-chip {
      font-size: 0.7rem;
      color: var(--cyan);
      background: var(--cyan-dim);
      border: 1px solid rgba(95, 215, 230, 0.28);
      padding: 0.16rem 0.5rem;
    }

    .briefing-section {
      background: var(--surface);
      border: 1px solid var(--border);
      padding: 1.15rem 1.25rem;
      margin-bottom: 1rem;
    }

    .briefing-section.diagnostic-section {
      border-color: rgba(242, 193, 78, 0.45);
      border-left: 3px solid var(--inference);
      background: linear-gradient(180deg, rgba(242, 193, 78, 0.05), var(--surface));
    }

    .briefing-section-title {
      font-size: 0.84rem;
      letter-spacing: 0.08em;
      text-transform: uppercase;
      color: var(--accent);
      margin-bottom: 0.75rem;
      padding-bottom: 0.45rem;
      border-bottom: 1px solid var(--border);
      font-weight: 700;
    }

    .diagnostic-section .briefing-section-title {
      color: var(--inference);
    }

    .dossier-prose p {
      font-size: 0.91rem;
      line-height: 1.75;
      color: var(--text);
      margin-bottom: 0.85rem;
    }

    .dossier-prose p:last-child {
      margin-bottom: 0;
    }

    .cited-footer {
      background: var(--surface);
      border: 1px solid var(--border-bright);
      padding: 1rem 1.2rem;
      margin-top: 1.1rem;
    }

    .cited-title {
      font-size: 0.74rem;
      letter-spacing: 0.08em;
      text-transform: uppercase;
      color: var(--cyan);
      margin-bottom: 0.7rem;
      font-weight: 700;
    }

    .cited-list {
      list-style: none;
      display: flex;
      flex-direction: column;
      gap: 0.5rem;
    }

    .cited-item {
      display: flex;
      flex-wrap: wrap;
      align-items: baseline;
      gap: 0.45rem 0.7rem;
      font-size: 0.82rem;
      padding: 0.45rem 0.65rem;
      background: var(--surface-alt);
      border: 1px solid var(--border);
    }

    .cited-id {
      font-size: 0.74rem;
      font-weight: 700;
      color: var(--accent);
      white-space: nowrap;
    }

    .cited-link {
      color: var(--link);
      text-decoration: none;
      border-bottom: 1px dotted rgba(102, 217, 239, 0.45);
    }

    .cited-link:hover,
    .cited-link:focus-visible {
      color: var(--accent);
      border-bottom-color: var(--accent);
      outline: none;
    }

    .cited-date {
      font-size: 0.72rem;
      color: var(--text-muted);
      margin-left: auto;
      white-space: nowrap;
    }

    .cited-missing {
      font-size: 0.75rem;
      color: var(--text-muted);
      font-style: italic;
    }

    .empty-state {
      background: var(--surface);
      border: 1px solid var(--border-bright);
      border-left: 3px solid var(--inference);
      padding: 1.6rem 1.45rem;
      text-align: left;
    }

    .empty-state h2 {
      font-size: 0.96rem;
      color: var(--heading);
      letter-spacing: 0.06em;
      text-transform: uppercase;
      margin-bottom: 0.55rem;
    }

    .empty-state p {
      font-size: 0.86rem;
      color: var(--text-muted);
      max-width: 72ch;
      margin-bottom: 0.5rem;
    }

    .station-footer {
      margin-top: 2rem;
      padding-top: 1rem;
      border-top: 1px solid var(--border);
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      gap: 0.6rem;
      font-size: 0.74rem;
      color: var(--text-muted);
    }

    .station-footer a {
      color: var(--link);
      text-decoration: none;
    }

    .station-footer a:hover {
      color: var(--accent);
      text-decoration: underline;
    }

    .drift-panel {
      margin-bottom: 1rem;
      padding: 0.9rem 1.15rem;
      background: var(--bg-panel);
      border: 1px solid var(--border);
    }

    .drift-panel-header {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 0.5rem;
      margin-bottom: 0.6rem;
    }

    .drift-panel-title {
      font-size: 0.72rem;
      letter-spacing: 0.1em;
      text-transform: uppercase;
      color: var(--accent-soft);
      font-weight: 600;
    }

    .drift-panel-stats {
      display: flex;
      flex-wrap: wrap;
      gap: 0.8rem;
      font-size: 0.72rem;
      color: var(--text-muted);
    }

    .drift-panel-stats strong {
      color: var(--accent);
    }

    .drift-chart-svg {
      display: block;
      width: 100%;
      height: 112px;
      overflow: visible;
    }

    .drift-dot {
      cursor: pointer;
      transition: r 0.15s ease;
    }

    .drift-dot:hover {
      r: 5.5;
    }

    .dir-controls {
      display: flex;
      flex-direction: column;
      gap: 0.65rem;
      margin-bottom: 1rem;
      padding: 0.85rem 1.05rem;
      background: var(--bg-panel);
      border: 1px solid var(--border);
    }

    .dir-controls-top {
      display: flex;
      flex-wrap: wrap;
      gap: 0.55rem;
      align-items: center;
    }

    .dir-search-input {
      flex: 1 1 240px;
      background: var(--bg-card);
      border: 1px solid var(--border);
      color: var(--text-main);
      font-family: var(--font-mono);
      font-size: 0.8rem;
      padding: 0.42rem 0.65rem;
      outline: none;
    }

    .dir-search-input:focus {
      border-color: var(--accent);
    }

    .dir-year-pills {
      display: flex;
      flex-wrap: wrap;
      gap: 0.35rem;
    }

    .year-pill {
      background: transparent;
      border: 1px solid var(--border);
      color: var(--text-muted);
      font-family: var(--font-mono);
      font-size: 0.72rem;
      padding: 0.24rem 0.6rem;
      cursor: pointer;
      transition: border-color 0.15s ease, color 0.15s ease, background 0.15s ease;
    }

    .year-pill:hover {
      border-color: var(--accent);
      color: var(--text-main);
    }

    .year-pill.is-active {
      border-color: var(--accent);
      color: var(--accent);
      background: rgba(69, 230, 168, 0.1);
    }

    @media (max-width: 640px) {
      body { padding: 1rem 0.65rem 2.5rem; }
      .station-header, .dossier-summary, .dossier-detail { padding: 1rem; }
      .cited-date { margin-left: 0; }
    }

    @media print {
      body { background: #fff !important; color: #111 !important; padding: 0; }
      body::after, .header-utilities, .dossier-actions, .dir-controls, .drift-panel { display: none !important; }
      .dossier-detail { display: block !important; background: #fff !important; }
      .station-header, .dossier-card, .tx-header, .briefing-section, .cited-footer {
        background: #fff !important;
        color: #111 !important;
        border-color: #999 !important;
        box-shadow: none !important;
      }
      a { color: #111 !important; }
    }
  </style>
</head>
<body>
  <main class="terminal-shell">
    <header class="station-header hud-frame">
      <div class="status-bar">
        <span class="status-indicator"><span class="pulse-dot"></span>HIGH-CLEARANCE UPLINK // HOMEWORLD DIRECTORATE</span>
        <div class="header-utilities">
          <a href="/" class="util-btn">Archive Stream</a>
          <a href="/rss" class="util-btn">RSS Feed</a>
          <span class="unit-callsign">UNIT 11-GAMMA</span>
        </div>
      </div>
      <div class="station-brand-row">
        <img src="/logo.svg" alt="Directive 88-Alpha emblem" class="station-logo" width="40" height="40">
        <h1 class="station-title">DIRECTIVE 88-ALPHA // DIRECTORATE BRIEFINGS</h1>
      </div>
      <p class="station-subtitle">Species-level philosophical synthesis transmitted directly by Observer Unit 11-Gamma to the Homeworld Directorate. Quarterly dossiers span 2020-Q1 through 2026-Q4, with monthly live transmissions beginning January 2027.</p>
      <div class="telemetry-strip">
        <span>Recipient: <strong>Homeworld Directorate</strong></span>
        <span>Filed Dossiers: <strong id="dir-count">{{TOTAL_BRIEFINGS}}</strong></span>
        <span>Latest Drift Index: <strong id="dir-latest-drift">{{LATEST_DRIFT}}</strong></span>
        <span>Cadence: <strong>Quarterly (2020–2026) · Monthly (2027+)</strong></span>
        <span>Sync: <strong>{{LAST_SYNC}}</strong></span>
      </div>
    </header>

    <section id="drift-panel" class="drift-panel hud-frame" aria-label="Semantic Drift Index Trajectory" hidden>
      <div class="drift-panel-header">
        <span class="drift-panel-title">Semantic Drift Index Trajectory // Emotive Terms per 1,000 Words</span>
        <div id="drift-stats" class="drift-panel-stats"></div>
      </div>
      <div id="drift-chart-wrap"></div>
    </section>

    <section class="dir-controls hud-frame" aria-label="Filter Directorate Briefings">
      <div class="dir-controls-top">
        <input type="search" id="dir-search" class="dir-search-input" placeholder="Search dossiers by ID, title, thesis, or cycle (e.g. 2024-Q2, sovereignty)..." aria-label="Search Directorate Briefings">
        <button type="button" id="dir-toggle-all-btn" class="util-btn">Expand Visible</button>
      </div>
      <div id="dir-year-pills" class="dir-year-pills" role="group" aria-label="Filter by year"></div>
    </section>

    <div class="section-bar">
      <span id="dir-summary">Showing <strong>{{TOTAL_BRIEFINGS}}</strong> High-Clearance Directorate Briefings</span>
      <span>Channel: Eyes-Only Synthesis // Drift Calibration Active</span>
    </div>

    <section id="directorate-list" class="dossier-list" aria-label="Directorate Briefings">
{{FALLBACK_BRIEFINGS_HTML}}
    </section>

    <footer class="station-footer">
      <span>&copy; {{MAX_YEAR}} DIRECTIVE 88-ALPHA // OBSERVER UNIT 11-GAMMA</span>
      <span><a href="/">Full Interactive Archive (2019-Present)</a> · <a href="/rss">RSS 2.0 Feed</a> · <a href="https://github.com/directive88/directive-88-alpha-v3" target="_blank" rel="noopener noreferrer">Open Source (GitHub)</a> · <a href="https://github.com/directive88/directive-88-alpha-v3/blob/main/LICENSE" target="_blank" rel="noopener noreferrer">MIT Licence</a></span>
    </footer>
  </main>

  <script id="directorate-bootstrap" type="application/json">{{EMBEDDED_BRIEFINGS_JSON}}</script>
  <script>
    (function () {
      const VALID_THEMES = ["phosphor", "amber", "slate", "violet", "dark", "manual"];
      try {
        const rawPrefs = window.localStorage.getItem("d88_reader_prefs");
        if (rawPrefs) {
          const prefs = JSON.parse(rawPrefs);
          if (prefs.theme && VALID_THEMES.includes(prefs.theme)) {
            document.documentElement.dataset.theme = prefs.theme;
          }
          if (prefs.size === "large") {
            document.documentElement.dataset.size = "large";
          }
          if (prefs.font === "sans") {
            document.documentElement.dataset.font = "sans";
          }
          if (prefs.scanlines === "off") {
            document.documentElement.dataset.scanlines = "off";
          }
        }
      } catch (_) {}

      const listEl = document.getElementById("directorate-list");
      const countEl = document.getElementById("dir-count");
      const latestDriftEl = document.getElementById("dir-latest-drift");
      const summaryEl = document.getElementById("dir-summary");
      const searchEl = document.getElementById("dir-search");
      const yearPillsEl = document.getElementById("dir-year-pills");
      const toggleAllBtn = document.getElementById("dir-toggle-all-btn");
      const driftPanelEl = document.getElementById("drift-panel");
      const driftStatsEl = document.getElementById("drift-stats");
      const driftChartWrapEl = document.getElementById("drift-chart-wrap");

      const LEGACY_BRIEFING_ALIASES = {
        "DIR-001": "DIR-2026-Q4",
        "DIR-2026-12": "DIR-2026-Q4",
        "DIR-H01": "DIR-2020-Q1",
        "DIR-H02": "DIR-2021-Q1",
        "DIR-H03": "DIR-2022-Q1",
        "DIR-H04": "DIR-2022-Q2",
      };

      const uiState = {
        briefings: [],
        year: "ALL",
        query: "",
        archiveMap: null,
        archivePromise: null,
      };

      function escapeHtml(value) {
        return String(value == null ? "" : value)
          .replace(/&/g, "&amp;")
          .replace(/</g, "&lt;")
          .replace(/>/g, "&gt;")
          .replace(/"/g, "&quot;")
          .replace(/'/g, "&#39;");
      }

      function entrySlug(entryId) {
        return String(entryId || "").trim().replace(/[^A-Za-z0-9._-]+/g, "-");
      }

      function formatParagraphs(text) {
        const clean = String(text || "").trim();
        if (!clean) {
          return "<p>No transmission content recorded for this section.</p>";
        }
        return clean
          .split(/\n\s*\n+/)
          .map((block) => block.trim())
          .filter(Boolean)
          .map((block) => `<p>${escapeHtml(block).replace(/\n/g, "<br>")}</p>`)
          .join("");
      }

      function formatDrift(val) {
        const num = Number(val);
        return Number.isFinite(num) ? `${num.toFixed(2)} / 1k words` : "N/A";
      }

      function getRequestedBriefingId() {
        try {
          const params = new URLSearchParams(window.location.search);
          const q = params.get("briefing");
          if (q) return q.trim().toUpperCase();
          const hash = (window.location.hash || "").replace(/^#/, "").trim();
          if (hash) return hash.toUpperCase();
        } catch (_) {}
        return "";
      }

      function syncUrlBriefing(briefingId) {
        try {
          const url = new URL(window.location.href);
          if (briefingId) {
            url.searchParams.set("briefing", briefingId);
          } else {
            url.searchParams.delete("briefing");
          }
          url.hash = "";
          window.history.replaceState(null, "", url.toString());
        } catch (_) {}
      }

      function ensureArchiveMap() {
        if (uiState.archiveMap) return Promise.resolve(uiState.archiveMap);
        if (!uiState.archivePromise) {
          uiState.archivePromise = fetch("./archive-index.json", { cache: "default" })
            .then((r) => (r.ok ? r.json() : null))
            .then((data) => {
              const map = new Map();
              if (data && Array.isArray(data.entries)) {
                data.entries.forEach((entry) => {
                  if (entry && entry.id) map.set(String(entry.id), entry);
                });
              }
              uiState.archiveMap = map;
              return map;
            })
            .catch(() => {
              uiState.archiveMap = new Map();
              return uiState.archiveMap;
            });
        }
        return uiState.archivePromise;
      }

      function renderCitedLogs(citedIds, archiveMap) {
        const ids = Array.isArray(citedIds) ? citedIds : [];
        if (!ids.length) {
          return '<p class="cited-missing">No individual field logs cited in this briefing.</p>';
        }
        const items = ids.map((rawId) => {
          const id = String(rawId || "").trim();
          if (!id) return "";
          const entry = archiveMap ? archiveMap.get(id) : null;
          const href = `/entry/${encodeURIComponent(entrySlug(id))}`;
          if (entry) {
            const dateText = entry.date || "";
            return (
              `<li class="cited-item">` +
                `<span class="cited-id">${escapeHtml(entry.id)}</span>` +
                `<a class="cited-link" href="${href}">${escapeHtml(entry.title || entry.id)}</a>` +
                (dateText ? `<span class="cited-date">${escapeHtml(dateText)}</span>` : "") +
              `</li>`
            );
          }
          return (
            `<li class="cited-item">` +
              `<span class="cited-id">${escapeHtml(id)}</span>` +
              `<a class="cited-link" href="${href}">Open Field Intercept ${escapeHtml(id)}</a>` +
            `</li>`
          );
        }).filter(Boolean);
        return `<ul class="cited-list">${items.join("")}</ul>`;
      }

      function hydrateCitedLogsInCard(card, briefing) {
        if (!card || card.dataset.citedHydrated === "1") return;
        const container = card.querySelector(".cited-list-wrap");
        if (!container) return;
        ensureArchiveMap().then((archiveMap) => {
          container.innerHTML = renderCitedLogs(briefing.citedLogs, archiveMap);
          card.dataset.citedHydrated = "1";
        });
      }

      function renderMetricsBlock(briefing) {
        const metrics = (briefing && typeof briefing.metrics === "object" && briefing.metrics) ? briefing.metrics : {};
        const logsCount = briefing.logsAnalysed != null ? briefing.logsAnalysed : (metrics.totalLogs != null ? metrics.totalLogs : 0);
        const driftVal = briefing.driftIndex != null ? briefing.driftIndex : metrics.driftPer1kWords;
        const totalWords = metrics.totalWords != null ? Number(metrics.totalWords).toLocaleString("en-AU") : "N/A";
        const emotiveHits = metrics.emotiveHits != null ? String(metrics.emotiveHits) : "N/A";
        const dateSpan = metrics.dateSpan ? String(metrics.dateSpan) : (briefing.cycle || "");
        const topTopics = Array.isArray(metrics.topTopics) ? metrics.topTopics : [];
        const topicChips = topTopics.length
          ? `<div class="topic-chips">${topTopics.map((item) => {
              const label = typeof item === "string" ? item : (item && item.topic ? `${item.topic} (${item.count})` : "");
              return label ? `<span class="topic-chip">${escapeHtml(label)}</span>` : "";
            }).join("")}</div>`
          : "";

        return (
          `<div class="tx-metrics-grid">` +
            `<div class="metric-cell"><span class="tx-field-label">Logs Analysed</span><div class="metric-val">${escapeHtml(logsCount)}</div></div>` +
            `<div class="metric-cell drift-cell"><span class="tx-field-label">Semantic Drift Index</span><div class="metric-val">${escapeHtml(formatDrift(driftVal))}</div></div>` +
            `<div class="metric-cell"><span class="tx-field-label">Words Analysed</span><div class="metric-val">${escapeHtml(totalWords)}</div></div>` +
            `<div class="metric-cell"><span class="tx-field-label">Emotive Terms Flagged</span><div class="metric-val">${escapeHtml(emotiveHits)}</div></div>` +
            `<div class="metric-cell"><span class="tx-field-label">Cycle Coverage</span><div class="metric-val" style="font-size:0.8rem;">${escapeHtml(dateSpan)}</div></div>` +
          `</div>` +
          topicChips
        );
      }

      function renderDriftChart(briefings) {
        if (!driftPanelEl || !driftChartWrapEl || !driftStatsEl) return;
        const chrono = briefings
          .slice()
          .reverse()
          .filter((b) => typeof b.driftIndex === "number" && Number.isFinite(b.driftIndex));
        if (chrono.length < 2) {
          driftPanelEl.hidden = true;
          return;
        }
        driftPanelEl.hidden = false;
        const vals = chrono.map((b) => b.driftIndex);
        const minV = Math.min(...vals);
        const maxV = Math.max(...vals);
        const avgV = vals.reduce((a, b) => a + b, 0) / vals.length;
        const latest = chrono[chrono.length - 1];
        driftStatsEl.innerHTML =
          `<span>Min: <strong>${minV.toFixed(2)}</strong></span>` +
          `<span>Avg: <strong>${avgV.toFixed(2)}</strong></span>` +
          `<span>Max: <strong>${maxV.toFixed(2)}</strong></span>` +
          `<span>Latest (${escapeHtml(latest.briefingId)}): <strong>${latest.driftIndex.toFixed(2)}</strong></span>`;

        const w = 960;
        const h = 112;
        const padL = 34;
        const padR = 14;
        const padT = 14;
        const padB = 24;
        const spanX = w - padL - padR;
        const spanY = h - padT - padB;
        const yMax = Math.max(maxV * 1.12, 1);

        const pts = chrono.map((b, i) => {
          const x = padL + (i / (chrono.length - 1)) * spanX;
          const y = padT + spanY - (b.driftIndex / yMax) * spanY;
          return { x, y, b };
        });

        const linePath = pts.map((p, i) => `${i === 0 ? "M" : "L"}${p.x.toFixed(1)},${p.y.toFixed(1)}`).join(" ");
        const areaPath = `${linePath} L${pts[pts.length - 1].x.toFixed(1)},${(padT + spanY).toFixed(1)} L${pts[0].x.toFixed(1)},${(padT + spanY).toFixed(1)} Z`;

        const labels = [];
        const step = Math.max(1, Math.floor(chrono.length / 7));
        pts.forEach((p, i) => {
          if (i === 0 || i === pts.length - 1 || i % step === 0) {
            const shortLbl = String(p.b.briefingId || "").replace(/^DIR-/, "");
            labels.push(`<text x="${p.x.toFixed(1)}" y="${h - 4}" text-anchor="middle" fill="var(--text-muted)" font-size="10">${escapeHtml(shortLbl)}</text>`);
          }
        });

        const dots = pts.map((p) =>
          `<circle class="drift-dot" data-jump-id="${escapeHtml(p.b.briefingId)}" cx="${p.x.toFixed(1)}" cy="${p.y.toFixed(1)}" r="3.6" fill="var(--accent)" stroke="var(--bg-void)" stroke-width="1.4"><title>${escapeHtml(p.b.briefingId)} (${escapeHtml(p.b.cycle)}): ${p.b.driftIndex.toFixed(2)} / 1k words (click to open)</title></circle>`
        ).join("");

        driftChartWrapEl.innerHTML =
          `<svg class="drift-chart-svg" viewBox="0 0 ${w} ${h}" role="img" aria-label="Semantic Drift Index across all Directorate Briefings">` +
            `<line x1="${padL}" y1="${padT}" x2="${w - padR}" y2="${padT}" stroke="var(--border-soft)" stroke-dasharray="3,3" />` +
            `<line x1="${padL}" y1="${(padT + spanY / 2).toFixed(1)}" x2="${w - padR}" y2="${(padT + spanY / 2).toFixed(1)}" stroke="var(--border-soft)" stroke-dasharray="3,3" />` +
            `<line x1="${padL}" y1="${padT + spanY}" x2="${w - padR}" y2="${padT + spanY}" stroke="var(--border)" />` +
            `<text x="${padL - 6}" y="${padT + 4}" text-anchor="end" fill="var(--text-muted)" font-size="10">${yMax.toFixed(0)}</text>` +
            `<text x="${padL - 6}" y="${padT + spanY + 3}" text-anchor="end" fill="var(--text-muted)" font-size="10">0</text>` +
            `<path d="${areaPath}" fill="var(--accent)" opacity="0.12" />` +
            `<path d="${linePath}" fill="none" stroke="var(--accent)" stroke-width="2" />` +
            dots +
            labels.join("") +
          `</svg>`;

        driftChartWrapEl.querySelectorAll(".drift-dot").forEach((dot) => {
          dot.addEventListener("click", () => {
            const bid = dot.getAttribute("data-jump-id") || "";
            if (!bid) return;
            uiState.year = "ALL";
            uiState.query = "";
            if (searchEl) searchEl.value = "";
            renderYearPills();
            renderBriefings(bid.toUpperCase());
          });
        });
      }

      function briefingYear(b) {
        const m = String(b.cycle || b.briefingId || b.date || "").match(/\b(20\d{2})\b/);
        return m ? m[1] : "";
      }

      function renderYearPills() {
        if (!yearPillsEl) return;
        const years = Array.from(new Set(uiState.briefings.map(briefingYear).filter(Boolean))).sort().reverse();
        const pills = ["ALL", ...years];
        yearPillsEl.innerHTML = pills.map((yr) => {
          const active = uiState.year === yr ? " is-active" : "";
          const label = yr === "ALL" ? `All (${uiState.briefings.length})` : yr;
          return `<button type="button" class="year-pill${active}" data-year="${escapeHtml(yr)}">${escapeHtml(label)}</button>`;
        }).join("");
        yearPillsEl.querySelectorAll(".year-pill").forEach((btn) => {
          btn.addEventListener("click", () => {
            uiState.year = btn.getAttribute("data-year") || "ALL";
            renderYearPills();
            renderBriefings("");
          });
        });
      }

      function getFilteredBriefings() {
        const q = uiState.query.trim().toLowerCase();
        return uiState.briefings.filter((b) => {
          if (uiState.year !== "ALL" && briefingYear(b) !== uiState.year) return false;
          if (!q) return true;
          const hay = `${b.briefingId || ""} ${b.cycle || ""} ${b.title || ""} ${b.thesis || ""}`.toLowerCase();
          return hay.includes(q);
        });
      }

      function renderBriefings(initialOpenId) {
        const total = uiState.briefings.length;
        const filtered = getFilteredBriefings();
        const count = filtered.length;
        if (countEl) countEl.textContent = String(total);
        if (latestDriftEl) {
          latestDriftEl.textContent = total ? formatDrift(uiState.briefings[0].driftIndex) : "Awaiting Cycle 1";
        }
        if (summaryEl) {
          if (count === total) {
            summaryEl.innerHTML = `Showing <strong>${total}</strong> High-Clearance Directorate Briefing${total === 1 ? "" : "s"}`;
          } else {
            summaryEl.innerHTML = `Showing <strong>${count}</strong> of <strong>${total}</strong> Directorate Briefings`;
          }
        }
        if (toggleAllBtn) toggleAllBtn.textContent = "Expand Visible";

        if (!total) {
          listEl.innerHTML =
            `<article class="empty-state hud-frame">` +
              `<h2>No Directorate Briefings Filed Yet</h2>` +
              `<p>Observer Unit 11-Gamma transmits high-clearance species-level philosophical syntheses to the Homeworld Directorate.</p>` +
              `<p>Browse the live and historical field record in the <a href="/" style="color:var(--link);">main Directive 88-Alpha archive</a>.</p>` +
            `</article>`;
          return;
        }

        if (!count) {
          listEl.innerHTML =
            `<article class="empty-state hud-frame">` +
              `<h2>No Matching Directorate Briefings</h2>` +
              `<p>No dossiers match the current filter. Clear the search query or select All years.</p>` +
            `</article>`;
          return;
        }

        const resolvedOpenId = LEGACY_BRIEFING_ALIASES[initialOpenId] || initialOpenId;
        const openTarget = resolvedOpenId || (count === 1 ? String(filtered[0].briefingId || "").toUpperCase() : "");
        const byId = new Map(filtered.map((b) => [String(b.briefingId || ""), b]));

        listEl.innerHTML = filtered.map((b) => {
          const bid = String(b.briefingId || "DIR-000");
          const bidUpper = bid.toUpperCase();
          const isOpen = openTarget === bidUpper;
          const content = (b && typeof b.content === "object" && b.content) ? b.content : {};
          const sec1 = content.speciesAssessment || content.species_assessment || "";
          const sec2 = content.strategicImplication || content.strategic_implication || "";
          const sec3 = content.selfDiagnosticAddendum || content.self_diagnostic_addendum || "";
          const citedCount = Array.isArray(b.citedLogs) ? b.citedLogs.length : 0;
          const standaloneHref = `/directorate/${encodeURIComponent(entrySlug(bid))}`;

          return (
            `<article class="dossier-card hud-frame${isOpen ? " is-open" : ""}" id="${escapeHtml(bid)}" data-briefing-id="${escapeHtml(bid)}">` +
              `<div class="dossier-summary" role="button" tabindex="0" aria-expanded="${isOpen ? "true" : "false"}" aria-controls="detail-${escapeHtml(bid)}">` +
                `<div class="dossier-meta-row">` +
                  `<div class="dossier-badges">` +
                    `<span class="briefing-id">${escapeHtml(bid)}</span>` +
                    `<span class="clearance-badge">Directorate Eyes-Only</span>` +
                    `<span class="cycle-label">${escapeHtml(b.cycle || "")}</span>` +
                  `</div>` +
                  `<time class="cycle-label" datetime="${escapeHtml(b.date || "")}">${escapeHtml(b.date || "")}</time>` +
                `</div>` +
                `<h2 class="dossier-title">${escapeHtml(b.title || bid)}</h2>` +
                `<div class="dossier-thesis">` +
                  `<span class="dossier-thesis-label">Core Philosophical Finding</span>` +
                  `${escapeHtml(b.thesis || "")}` +
                `</div>` +
                `<div class="dossier-kpi-row">` +
                  `<div class="kpi-pills">` +
                    `<span class="kpi-pill">Logs Analysed: <strong>${escapeHtml(b.logsAnalysed != null ? b.logsAnalysed : 0)}</strong></span>` +
                    `<span class="kpi-pill drift">Drift Index: <strong>${escapeHtml(formatDrift(b.driftIndex))}</strong></span>` +
                    `<span class="kpi-pill">Cited Transmissions: <strong>${citedCount}</strong></span>` +
                  `</div>` +
                  `<div class="dossier-actions">` +
                    `<a class="util-btn" href="${standaloneHref}">Standalone Page</a>` +
                    `<button type="button" class="util-btn toggle-dossier-btn">${isOpen ? "Close Dossier" : "Open Dossier"}</button>` +
                  `</div>` +
                `</div>` +
              `</div>` +
              `<div class="dossier-detail" id="detail-${escapeHtml(bid)}">` +
                `<div class="tx-header">` +
                  `<div class="tx-header-kicker">Transmission Header // Direct Homeworld Relay</div>` +
                  `<div class="tx-meta-grid">` +
                    `<div><span class="tx-field-label">Origin</span><span class="tx-field-val">Observer Unit 11-Gamma</span></div>` +
                    `<div><span class="tx-field-label">Recipient</span><span class="tx-field-val">${escapeHtml(b.recipient || "Homeworld Directorate")}</span></div>` +
                    `<div><span class="tx-field-label">Briefing ID</span><span class="tx-field-val">${escapeHtml(bid)}</span></div>` +
                    `<div><span class="tx-field-label">Cycle Covered</span><span class="tx-field-val">${escapeHtml(b.cycle || "")}</span></div>` +
                    `<div><span class="tx-field-label">Filed Date (UTC)</span><span class="tx-field-val">${escapeHtml(b.date || "")}</span></div>` +
                  `</div>` +
                  renderMetricsBlock(b) +
                `</div>` +
                `<section class="briefing-section">` +
                  `<h3 class="briefing-section-title">I. Species Assessment</h3>` +
                  `<div class="dossier-prose">${formatParagraphs(sec1)}</div>` +
                `</section>` +
                `<section class="briefing-section">` +
                  `<h3 class="briefing-section-title">II. Strategic Implication</h3>` +
                  `<div class="dossier-prose">${formatParagraphs(sec2)}</div>` +
                `</section>` +
                `<section class="briefing-section diagnostic-section">` +
                  `<h3 class="briefing-section-title">III. Self-Diagnostic Addendum // Calibration Audit</h3>` +
                  `<div class="dossier-prose">${formatParagraphs(sec3)}</div>` +
                `</section>` +
                `<footer class="cited-footer">` +
                  `<div class="cited-title">Cited Transmissions (${citedCount})</div>` +
                  `<div class="cited-list-wrap">${renderCitedLogs(b.citedLogs, uiState.archiveMap)}</div>` +
                  `<div style="margin-top:0.8rem;display:flex;flex-wrap:wrap;gap:0.5rem;">` +
                    `<button type="button" class="util-btn copy-briefing-link-btn" data-briefing-id="${escapeHtml(bid)}">Copy Dossier Link</button>` +
                    `<a class="util-btn" href="${standaloneHref}">Open Standalone Dossier</a>` +
                    `<a class="util-btn" href="/">Explore Full Archive</a>` +
                  `</div>` +
                `</footer>` +
              `</div>` +
            `</article>`
          );
        }).join("");

        listEl.querySelectorAll(".dossier-card").forEach((card) => {
          const summary = card.querySelector(".dossier-summary");
          const toggleBtn = card.querySelector(".toggle-dossier-btn");
          const copyBtn = card.querySelector(".copy-briefing-link-btn");
          const bid = card.getAttribute("data-briefing-id") || "";
          const briefingObj = byId.get(bid);

          if (card.classList.contains("is-open") && briefingObj) {
            hydrateCitedLogsInCard(card, briefingObj);
          }

          function toggleCard(e) {
            if (e && e.target && e.target.closest("a")) return;
            const nowOpen = !card.classList.contains("is-open");
            card.classList.toggle("is-open", nowOpen);
            if (summary) summary.setAttribute("aria-expanded", nowOpen ? "true" : "false");
            if (toggleBtn) toggleBtn.textContent = nowOpen ? "Close Dossier" : "Open Dossier";
            if (nowOpen && briefingObj) hydrateCitedLogsInCard(card, briefingObj);
            syncUrlBriefing(nowOpen ? bid : "");
          }

          if (summary) {
            summary.addEventListener("click", toggleCard);
            summary.addEventListener("keydown", (e) => {
              if (e.key === "Enter" || e.key === " ") {
                e.preventDefault();
                toggleCard(e);
              }
            });
          }

          if (copyBtn) {
            copyBtn.addEventListener("click", (e) => {
              e.stopPropagation();
              const shareUrl = `${window.location.origin}/directorate/${encodeURIComponent(entrySlug(bid))}`;
              if (navigator.clipboard && navigator.clipboard.writeText) {
                navigator.clipboard.writeText(shareUrl).catch(() => {});
              }
              copyBtn.textContent = "Link Copied";
              setTimeout(() => { copyBtn.textContent = "Copy Dossier Link"; }, 1600);
            });
          }
        });

        if (resolvedOpenId) {
          const targetEl = document.getElementById(resolvedOpenId);
          if (targetEl) {
            targetEl.scrollIntoView({ behavior: "smooth", block: "start" });
          }
        }
      }

      function readBootstrapBriefings() {
        try {
          const node = document.getElementById("directorate-bootstrap");
          if (!node) return [];
          const parsed = JSON.parse(node.textContent || "[]");
          return Array.isArray(parsed) ? parsed : [];
        } catch (_) {
          return [];
        }
      }

      if (searchEl) {
        searchEl.addEventListener("input", () => {
          uiState.query = searchEl.value || "";
          renderBriefings("");
        });
      }

      if (toggleAllBtn) {
        toggleAllBtn.addEventListener("click", () => {
          const cards = Array.from(listEl.querySelectorAll(".dossier-card"));
          const anyClosed = cards.some((c) => !c.classList.contains("is-open"));
          const byId = new Map(uiState.briefings.map((b) => [String(b.briefingId || ""), b]));
          cards.forEach((card) => {
            card.classList.toggle("is-open", anyClosed);
            const summary = card.querySelector(".dossier-summary");
            const btn = card.querySelector(".toggle-dossier-btn");
            if (summary) summary.setAttribute("aria-expanded", anyClosed ? "true" : "false");
            if (btn) btn.textContent = anyClosed ? "Close Dossier" : "Open Dossier";
            if (anyClosed) {
              const bid = card.getAttribute("data-briefing-id") || "";
              const bObj = byId.get(bid);
              if (bObj) hydrateCitedLogsInCard(card, bObj);
            }
          });
          toggleAllBtn.textContent = anyClosed ? "Collapse Visible" : "Expand Visible";
        });
      }

      async function init() {
        uiState.briefings = readBootstrapBriefings();
        if (!uiState.briefings.length) {
          try {
            const resp = await fetch("./directorate-index.json", { cache: "no-cache" });
            if (resp.ok) {
              const data = await resp.json();
              if (data && Array.isArray(data.briefings)) uiState.briefings = data.briefings;
            }
          } catch (_) {}
        }
        renderDriftChart(uiState.briefings);
        renderYearPills();
        renderBriefings(getRequestedBriefingId());
      }

      init();
    })();
  </script>
</body>
</html>
"""


def _directorate_sort_key(briefing: dict[str, Any]) -> tuple[int, int, int, str, int]:
    """Sort Directorate briefings newest-first chronologically across monthly, quarterly, and annual cycles."""
    cycle = str(briefing.get("cycle", "")).strip()
    date_str = str(briefing.get("date", "")).strip()
    bid = str(briefing.get("briefingId", "")).strip()
    m_seq = re.search(r"(\d+)$", bid)
    seq = int(m_seq.group(1)) if m_seq else 0

    m_monthly = re.search(r"(\d{4})-(\d{2})$", cycle)
    if m_monthly:
        return (int(m_monthly.group(1)), int(m_monthly.group(2)), 3, date_str, seq)

    m_quarterly = re.search(r"(\d{4})-Q([1-4])$", cycle, flags=re.IGNORECASE)
    if m_quarterly:
        return (int(m_quarterly.group(1)), int(m_quarterly.group(2)) * 3, 2, date_str, seq)

    m_annual = re.search(r"(\d{4})$", cycle)
    if m_annual:
        return (int(m_annual.group(1)), 12, 1, date_str, seq)

    return (0, 0, 0, date_str, seq)


def load_all_directorate_briefings(directorate_dir: Path) -> list[dict[str, Any]]:
    """Load all monthly Directorate Briefing JSON files from src/content/directorate/*.json."""
    briefings: list[dict[str, Any]] = []
    if not directorate_dir.is_dir():
        return briefings

    for json_path in sorted(directorate_dir.glob("*.json")):
        try:
            data = json.loads(json_path.read_text(encoding="utf-8"))
        except Exception as exc:
            print(f"[WARN] Skipping malformed Directorate briefing {json_path.name}: {exc}", file=sys.stderr)
            continue
        if not isinstance(data, dict) or not data.get("briefingId"):
            continue
        briefings.append(data)

    briefings.sort(key=_directorate_sort_key, reverse=True)
    return briefings


def build_directorate_index(
    directorate_dir: Path,
    utc_now: datetime,
    output_path: Path,
) -> dict[str, Any]:
    """Compile src/content/directorate/*.json into site/directorate-index.json."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    briefings = load_all_directorate_briefings(directorate_dir)
    payload: dict[str, Any] = {
        "generated_at": utc_now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "total_briefings": len(briefings),
        "briefings": briefings,
    }
    output_path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return payload


def _render_directorate_paragraphs_ssr(text: str) -> str:
    clean = str(text or "").strip()
    if not clean:
        return "<p>No transmission content recorded for this section.</p>"
    blocks = [b.strip() for b in re.split(r"\n\s*\n+", clean) if b.strip()]
    return "".join(f"<p>{html.escape(b).replace(chr(10), '<br>')}</p>" for b in blocks)


def render_directorate_page(
    directorate_index: dict[str, Any],
    archive_index: dict[str, Any],
    output_path: Path,
) -> None:
    """Render the static Directorate Briefings dossier page at site/directorate.html."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    briefings = directorate_index.get("briefings", [])

    last_sync = format_utc_timestamp(str(directorate_index.get("generated_at", "")))
    max_year = str(directorate_index.get("generated_at", ""))[:4] or str(datetime.now(timezone.utc).year)
    if briefings:
        latest_drift_raw = briefings[0].get("driftIndex")
        latest_drift = (
            f"{float(latest_drift_raw):.2f} / 1k words"
            if isinstance(latest_drift_raw, (int, float))
            else "N/A"
        )
    else:
        latest_drift = "Awaiting Cycle 1"

    # Keep SSR HTML lightweight (summary cards + direct links to standalone SEO pages) so
    # site/directorate.html does not duplicate 280+ KB of full prose already in #directorate-bootstrap.
    ssr_cards: list[str] = []
    if not briefings:
        ssr_cards.append(
            """      <article class="empty-state hud-frame">
        <h2>No Directorate Briefings Filed Yet</h2>
        <p>Observer Unit 11-Gamma transmits species-level philosophical syntheses to the Homeworld Directorate.</p>
        <p>Browse the live and historical field record in the <a href="/" style="color:var(--link);">main Directive 88-Alpha archive</a>.</p>
      </article>"""
        )
    else:
        for idx, b in enumerate(briefings):
            bid = str(b.get("briefingId", f"DIR-{idx + 1:03d}"))
            cycle = str(b.get("cycle", ""))
            bdate = str(b.get("date", ""))
            title = str(b.get("title", bid))
            thesis = str(b.get("thesis", ""))
            logs_analysed = b.get("logsAnalysed", 0)
            drift_val = b.get("driftIndex")
            drift_label = f"{float(drift_val):.2f} / 1k words" if isinstance(drift_val, (int, float)) else "N/A"
            cited_logs = b.get("citedLogs") if isinstance(b.get("citedLogs"), list) else []
            standalone_href = f"/directorate/{html.escape(entry_slug(bid), quote=True)}"
            ssr_cards.append(
                f"""      <article class="dossier-card hud-frame" id="{html.escape(bid)}" data-briefing-id="{html.escape(bid)}">
        <div class="dossier-summary">
          <div class="dossier-meta-row">
            <div class="dossier-badges">
              <span class="briefing-id">{html.escape(bid)}</span>
              <span class="clearance-badge">Directorate Eyes-Only</span>
              <span class="cycle-label">{html.escape(cycle)}</span>
            </div>
            <time class="cycle-label" datetime="{html.escape(bdate)}">{html.escape(bdate)}</time>
          </div>
          <h2 class="dossier-title"><a href="{standalone_href}" style="color:inherit;text-decoration:none;">{html.escape(title)}</a></h2>
          <div class="dossier-thesis">
            <span class="dossier-thesis-label">Core Philosophical Finding</span>
            {html.escape(thesis)}
          </div>
          <div class="dossier-kpi-row">
            <div class="kpi-pills">
              <span class="kpi-pill">Logs Analysed: <strong>{html.escape(str(logs_analysed))}</strong></span>
              <span class="kpi-pill drift">Drift Index: <strong>{html.escape(drift_label)}</strong></span>
              <span class="kpi-pill">Cited Transmissions: <strong>{len(cited_logs)}</strong></span>
            </div>
            <div class="dossier-actions">
              <a class="util-btn" href="{standalone_href}">Read Full Dossier</a>
            </div>
          </div>
        </div>
      </article>"""
            )

    embedded_json = json.dumps(briefings, ensure_ascii=False).replace("</", "<\\/")
    page = (
        DIRECTORATE_PAGE_TEMPLATE.replace("{{TOTAL_BRIEFINGS}}", str(len(briefings)))
        .replace("{{LATEST_DRIFT}}", html.escape(latest_drift))
        .replace("{{LAST_SYNC}}", html.escape(last_sync))
        .replace("{{MAX_YEAR}}", html.escape(max_year))
        .replace("{{FALLBACK_BRIEFINGS_HTML}}", "\n".join(ssr_cards))
        .replace("{{EMBEDDED_BRIEFINGS_JSON}}", embedded_json)
    )
    output_path.write_text(page, encoding="utf-8")


def render_directorate_pages(
    directorate_index: dict[str, Any],
    archive_index: dict[str, Any],
    output_dir: Path,
) -> int:
    """Render standalone SEO HTML pages for every Directorate Briefing in site/directorate/<id>.html."""
    output_dir.mkdir(parents=True, exist_ok=True)
    briefings = directorate_index.get("briefings", [])
    archive_by_id = {
        str(e["id"]): e for e in archive_index.get("entries", []) if isinstance(e, dict) and e.get("id")
    }
    max_year = str(directorate_index.get("generated_at", ""))[:4] or str(datetime.now(timezone.utc).year)

    style_match = re.search(r"<style>.*?</style>", DIRECTORATE_PAGE_TEMPLATE, flags=re.DOTALL)
    shared_style = style_match.group(0) if style_match else ""

    written_names: set[str] = set()
    for idx, b in enumerate(briefings):
        bid = str(b.get("briefingId", "")).strip()
        if not bid:
            continue
        slug = entry_slug(bid)
        filename = f"{slug}.html"
        written_names.add(filename)

        cycle = str(b.get("cycle", bid))
        bdate = str(b.get("date", ""))
        title = str(b.get("title", bid))
        thesis = str(b.get("thesis", ""))
        recipient = str(b.get("recipient", "Homeworld Directorate"))
        logs_analysed = b.get("logsAnalysed", 0)
        drift_val = b.get("driftIndex")
        drift_label = f"{float(drift_val):.2f} / 1k words" if isinstance(drift_val, (int, float)) else "N/A"
        metrics = b.get("metrics") if isinstance(b.get("metrics"), dict) else {}
        total_words = f"{int(metrics['totalWords']):,}" if isinstance(metrics.get("totalWords"), (int, float)) else "N/A"
        emotive_hits = str(metrics.get("emotiveHits", "N/A"))
        date_span = str(metrics.get("dateSpan") or cycle)
        top_topics = metrics.get("topTopics") if isinstance(metrics.get("topTopics"), list) else []
        topic_chips = (
            '<div class="topic-chips">'
            + "".join(
                f'<span class="topic-chip">{html.escape(f"{t["topic"]} ({t["count"]})" if isinstance(t, dict) and t.get("topic") else str(t))}</span>'
                for t in top_topics
            )
            + "</div>"
            if top_topics
            else ""
        )

        content = b.get("content") if isinstance(b.get("content"), dict) else {}
        sec1 = _render_directorate_paragraphs_ssr(str(content.get("speciesAssessment", "")))
        sec2 = _render_directorate_paragraphs_ssr(str(content.get("strategicImplication", "")))
        sec3 = _render_directorate_paragraphs_ssr(str(content.get("selfDiagnosticAddendum", "")))

        cited_logs = b.get("citedLogs") if isinstance(b.get("citedLogs"), list) else []
        cited_items: list[str] = []
        for raw_cid in cited_logs:
            cid = str(raw_cid).strip()
            if not cid:
                continue
            matched = archive_by_id.get(cid)
            href = f"/entry/{html.escape(entry_slug(cid), quote=True)}"
            if matched:
                ctitle = html.escape(str(matched.get("title", cid)))
                cdate = html.escape(str(matched.get("date", "")))
                cited_items.append(
                    f'<li class="cited-item"><span class="cited-id">{html.escape(cid)}</span>'
                    f'<a class="cited-link" href="{href}">{ctitle}</a>'
                    f'<span class="cited-date">{cdate}</span></li>'
                )
            else:
                cited_items.append(
                    f'<li class="cited-item"><span class="cited-id">{html.escape(cid)}</span>'
                    f'<a class="cited-link" href="{href}">Open Field Intercept {html.escape(cid)}</a></li>'
                )
        cited_html = (
            f'<ul class="cited-list">{"".join(cited_items)}</ul>'
            if cited_items
            else '<p class="cited-missing">No individual field logs cited in this briefing.</p>'
        )

        # briefings is newest-first: idx + 1 is older (previous), idx - 1 is newer (next)
        prev_b = briefings[idx + 1] if idx + 1 < len(briefings) else None
        next_b = briefings[idx - 1] if idx > 0 else None
        nav_links: list[str] = []
        if prev_b:
            pbid = str(prev_b.get("briefingId", ""))
            nav_links.append(
                f'<a class="util-btn" href="/directorate/{html.escape(entry_slug(pbid), quote=True)}">&larr; {html.escape(pbid)}</a>'
            )
        nav_links.append('<a class="util-btn" href="/directorate">All Directorate Briefings</a>')
        if next_b:
            nbid = str(next_b.get("briefingId", ""))
            nav_links.append(
                f'<a class="util-btn" href="/directorate/{html.escape(entry_slug(nbid), quote=True)}">{html.escape(nbid)} &rarr;</a>'
            )

        canonical_url = directorate_permalink_url(bid)
        meta_desc = thesis if len(thesis) <= 158 else thesis[:155].rsplit(" ", 1)[0] + "..."
        published_iso = f"{bdate}T12:00:00Z" if re.match(r"^\d{4}-\d{2}-\d{2}$", bdate) else str(directorate_index.get("generated_at", ""))
        json_ld = json.dumps(
            {
                "@context": "https://schema.org",
                "@graph": [
                    {
                        "@type": "Article",
                        "headline": title,
                        "description": thesis,
                        "datePublished": published_iso,
                        "dateModified": published_iso,
                        "mainEntityOfPage": canonical_url,
                        "author": {"@type": "Organization", "name": "Observer Unit 11-Gamma (Directive 88-Alpha)"},
                        "publisher": {
                            "@type": "Organization",
                            "name": "Directive 88-Alpha",
                            "url": f"{SITE_URL}/",
                            "logo": {
                                "@type": "ImageObject",
                                "url": f"{SITE_URL}/logo-512.png",
                                "width": 512,
                                "height": 512,
                            },
                        },
                        "image": [f"{SITE_URL}/og-card.jpg"],
                        "inLanguage": "en-AU",
                    },
                    {
                        "@type": "BreadcrumbList",
                        "itemListElement": [
                            {
                                "@type": "ListItem",
                                "position": 1,
                                "name": "Home",
                                "item": f"{SITE_URL}/",
                            },
                            {
                                "@type": "ListItem",
                                "position": 2,
                                "name": "Directorate",
                                "item": f"{SITE_URL}/directorate",
                            },
                            {
                                "@type": "ListItem",
                                "position": 3,
                                "name": title,
                                "item": canonical_url,
                            },
                        ],
                    },
                ],
            },
            ensure_ascii=False,
        ).replace("</", "<\\/")

        page = f"""<!DOCTYPE html>
<html lang="en-AU">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="theme-color" content="#070b0a">
  <title>{html.escape(title)} · Directorate · Directive 88-Alpha</title>
  <meta name="description" content="{html.escape(meta_desc, quote=True)}">
  <meta name="robots" content="max-image-preview:large">
  <link rel="canonical" href="{html.escape(canonical_url, quote=True)}">
  <meta property="og:site_name" content="Directive 88-Alpha">
  <meta property="og:title" content="{html.escape(f'{title} · Directive 88-Alpha', quote=True)}">
  <meta property="og:description" content="{html.escape(meta_desc, quote=True)}">
  <meta property="og:type" content="article">
  <meta property="og:url" content="{html.escape(canonical_url, quote=True)}">
  <meta property="og:image" content="{SITE_URL}/og-card.jpg">
  <meta property="article:published_time" content="{html.escape(published_iso, quote=True)}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{html.escape(f'{title} · Directive 88-Alpha', quote=True)}">
  <meta name="twitter:description" content="{html.escape(meta_desc, quote=True)}">
  <meta name="twitter:image" content="{SITE_URL}/og-card.jpg">
  <link rel="icon" href="/favicon.ico" sizes="32x32">
  <link rel="icon" type="image/png" sizes="32x32" href="/favicon-32x32.png">
  <link rel="icon" type="image/png" sizes="48x48" href="/favicon-48x48.png">
  <link rel="icon" type="image/png" sizes="96x96" href="/favicon-96x96.png">
  <link rel="icon" type="image/svg+xml" href="/favicon.svg">
  <link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">
  <link rel="manifest" href="/site.webmanifest">
  <link rel="alternate" type="application/rss+xml" title="Directive 88-Alpha RSS 2.0 Feed" href="/feed.xml">
  <script type="application/ld+json">{json_ld}</script>
  {shared_style}
  <style>
    .dossier-card.is-open .dossier-detail {{ display: block; }}
    .dossier-nav {{ display: flex; flex-wrap: wrap; justify-content: space-between; gap: 0.6rem; margin-top: 1.25rem; }}
  </style>
</head>
<body>
  <main class="terminal-shell">
    <header class="station-header hud-frame">
      <div class="status-bar">
        <span class="status-indicator"><span class="pulse-dot"></span>HIGH-CLEARANCE UPLINK // {html.escape(bid)}</span>
        <div class="header-utilities">
          <a href="/directorate" class="util-btn">All Briefings</a>
          <a href="/" class="util-btn">Archive Stream</a>
          <a href="/rss" class="util-btn">RSS Feed</a>
          <span class="unit-callsign">UNIT 11-GAMMA</span>
        </div>
      </div>
      <div class="station-brand-row">
        <img src="/logo.svg" alt="Directive 88-Alpha emblem" class="station-logo" width="38" height="38">
        <h1 class="station-title">{html.escape(bid)} // {html.escape(cycle)}</h1>
      </div>
      <div class="telemetry-strip">
        <span>Recipient: <strong>{html.escape(recipient)}</strong></span>
        <span>Filed (UTC): <strong>{html.escape(bdate)}</strong></span>
        <span>Logs Analysed: <strong>{html.escape(str(logs_analysed))}</strong></span>
        <span>Drift Index: <strong>{html.escape(drift_label)}</strong></span>
      </div>
    </header>

    <article class="dossier-card hud-frame is-open" id="{html.escape(bid)}">
      <div class="dossier-summary" style="cursor:default;">
        <div class="dossier-meta-row">
          <div class="dossier-badges">
            <span class="briefing-id">{html.escape(bid)}</span>
            <span class="clearance-badge">Directorate Eyes-Only</span>
            <span class="cycle-label">{html.escape(cycle)}</span>
          </div>
          <time class="cycle-label" datetime="{html.escape(bdate)}">{html.escape(bdate)}</time>
        </div>
        <h2 class="dossier-title">{html.escape(title)}</h2>
        <div class="dossier-thesis">
          <span class="dossier-thesis-label">Core Philosophical Finding</span>
          {html.escape(thesis)}
        </div>
      </div>
      <div class="dossier-detail" style="display:block;">
        <div class="tx-header">
          <div class="tx-header-kicker">Transmission Header // Direct Homeworld Relay</div>
          <div class="tx-meta-grid">
            <div><span class="tx-field-label">Origin</span><span class="tx-field-val">Observer Unit 11-Gamma</span></div>
            <div><span class="tx-field-label">Recipient</span><span class="tx-field-val">{html.escape(recipient)}</span></div>
            <div><span class="tx-field-label">Briefing ID</span><span class="tx-field-val">{html.escape(bid)}</span></div>
            <div><span class="tx-field-label">Cycle Covered</span><span class="tx-field-val">{html.escape(cycle)}</span></div>
            <div><span class="tx-field-label">Filed Date (UTC)</span><span class="tx-field-val">{html.escape(bdate)}</span></div>
          </div>
          <div class="tx-metrics-grid">
            <div class="metric-cell"><span class="tx-field-label">Logs Analysed</span><div class="metric-val">{html.escape(str(logs_analysed))}</div></div>
            <div class="metric-cell drift-cell"><span class="tx-field-label">Semantic Drift Index</span><div class="metric-val">{html.escape(drift_label)}</div></div>
            <div class="metric-cell"><span class="tx-field-label">Words Analysed</span><div class="metric-val">{html.escape(total_words)}</div></div>
            <div class="metric-cell"><span class="tx-field-label">Emotive Terms Flagged</span><div class="metric-val">{html.escape(emotive_hits)}</div></div>
            <div class="metric-cell"><span class="tx-field-label">Cycle Coverage</span><div class="metric-val" style="font-size:0.8rem;">{html.escape(date_span)}</div></div>
          </div>
          {topic_chips}
        </div>
        <section class="briefing-section">
          <h3 class="briefing-section-title">I. Species Assessment</h3>
          <div class="dossier-prose">{sec1}</div>
        </section>
        <section class="briefing-section">
          <h3 class="briefing-section-title">II. Strategic Implication</h3>
          <div class="dossier-prose">{sec2}</div>
        </section>
        <section class="briefing-section diagnostic-section">
          <h3 class="briefing-section-title">III. Self-Diagnostic Addendum // Calibration Audit</h3>
          <div class="dossier-prose">{sec3}</div>
        </section>
        <footer class="cited-footer">
          <div class="cited-title">Cited Transmissions ({len(cited_logs)})</div>
          {cited_html}
        </footer>
      </div>
    </article>

    <nav class="dossier-nav" aria-label="Directorate Briefing Navigation">
      {"".join(nav_links)}
    </nav>

    <footer class="station-footer">
      <span>&copy; {html.escape(max_year)} DIRECTIVE 88-ALPHA // OBSERVER UNIT 11-GAMMA</span>
      <span><a href="/directorate">All Directorate Briefings</a> · <a href="/">Full Archive (2019-Present)</a> · <a href="/rss">RSS 2.0 Feed</a> · <a href="https://github.com/directive88/directive-88-alpha-v3/blob/main/LICENSE" target="_blank" rel="noopener noreferrer">MIT Licence</a></span>
    </footer>
  </main>
  <script>
    (function () {{
      const VALID_THEMES = ["phosphor", "amber", "slate", "violet", "dark", "manual"];
      try {{
        const raw = window.localStorage.getItem("d88_reader_prefs");
        if (raw) {{
          const prefs = JSON.parse(raw);
          if (prefs.theme && VALID_THEMES.includes(prefs.theme)) document.documentElement.dataset.theme = prefs.theme;
          if (prefs.size === "large") document.documentElement.dataset.size = "large";
          if (prefs.font === "sans") document.documentElement.dataset.font = "sans";
          if (prefs.scanlines === "off") document.documentElement.dataset.scanlines = "off";
        }}
      }} catch (_) {{}}
    }})();
  </script>
</body>
</html>
"""
        (output_dir / filename).write_text(page, encoding="utf-8")

    # Clean up stale Directorate dossier pages
    for existing in output_dir.glob("*.html"):
        if existing.name not in written_names:
            existing.unlink()

    return len(written_names)


def build_seo_files(
    archive_index: dict[str, Any],
    sitemap_path: Path,
    robots_path: Path,
    directorate_index: dict[str, Any] | None = None,
) -> None:
    """Generate site/robots.txt and site/sitemap.xml for search engine indexing."""
    sitemap_path.parent.mkdir(parents=True, exist_ok=True)
    generated_date = (
        str(archive_index.get("generated_at", ""))[:10]
        or datetime.now(timezone.utc).strftime("%Y-%m-%d")
    )

    robots_txt = f"""User-agent: *
Allow: /

Sitemap: {SITE_URL}/sitemap.xml
"""
    robots_path.write_text(robots_txt, encoding="utf-8")

    urls: list[str] = [
        f"""  <url>
    <loc>{SITE_URL}/</loc>
    <lastmod>{generated_date}</lastmod>
    <changefreq>hourly</changefreq>
    <priority>1.0</priority>
  </url>""",
        f"""  <url>
    <loc>{SITE_URL}/directorate</loc>
    <lastmod>{generated_date}</lastmod>
    <changefreq>monthly</changefreq>
    <priority>0.9</priority>
  </url>""",
        f"""  <url>
    <loc>{SITE_URL}/rss</loc>
    <lastmod>{generated_date}</lastmod>
    <changefreq>hourly</changefreq>
    <priority>0.8</priority>
  </url>""",
        f"""  <url>
    <loc>{SITE_URL}/feed.xml</loc>
    <lastmod>{generated_date}</lastmod>
    <changefreq>hourly</changefreq>
    <priority>0.7</priority>
  </url>""",
    ]

    if directorate_index:
        for b in directorate_index.get("briefings", []):
            bid = str(b.get("briefingId", "")).strip()
            if not bid:
                continue
            bdate = xml_escape(str(b.get("date") or generated_date))
            loc = xml_escape(directorate_permalink_url(bid))
            urls.append(
                f"""  <url>
    <loc>{loc}</loc>
    <lastmod>{bdate}</lastmod>
    <changefreq>monthly</changefreq>
    <priority>0.88</priority>
  </url>"""
            )

    for entry in archive_index.get("entries", []):
        eid = str(entry["id"])
        edate = xml_escape(str(entry.get("date", generated_date)))
        priority = "0.85" if entry.get("kind") in ("live", "daily_digest", "internal_log") else "0.7"
        loc = xml_escape(entry_permalink_url(eid))
        urls.append(
            f"""  <url>
    <loc>{loc}</loc>
    <lastmod>{edate}</lastmod>
    <priority>{priority}</priority>
  </url>"""
        )

    sitemap_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(urls)
        + "\n</urlset>\n"
    )
    sitemap_path.write_text(sitemap_xml, encoding="utf-8")


def render_platform_files(
    not_found_path: Path,
    headers_path: Path,
    redirects_path: Path,
    active_ids: set[str] | None = None,
) -> None:
    """Generate Cloudflare Pages 404.html, _headers, and _redirects."""
    not_found_path.parent.mkdir(parents=True, exist_ok=True)
    not_found_html = """<!DOCTYPE html>
<html lang="en-AU">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="theme-color" content="#070b0a">
  <title>404 Not Found · Directive 88-Alpha</title>
  <meta name="robots" content="noindex">
  <link rel="icon" href="/favicon.ico" sizes="32x32">
  <link rel="icon" type="image/png" sizes="32x32" href="/favicon-32x32.png">
  <link rel="icon" type="image/png" sizes="48x48" href="/favicon-48x48.png">
  <link rel="icon" type="image/png" sizes="96x96" href="/favicon-96x96.png">
  <link rel="icon" type="image/svg+xml" href="/favicon.svg">
  <link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">
  <link rel="manifest" href="/site.webmanifest">
  <style>
    :root {
      --bg: #070b0a;
      --surface: #0c1412;
      --surface-alt: #101c19;
      --border: #1e3a32;
      --border-bright: #2e6052;
      --text: #d7e7e0;
      --text-muted: #84a498;
      --heading: #f0faf6;
      --accent: #45e6a8;
      --accent-dim: rgba(69, 230, 168, 0.12);
      --inference: #f2c14e;
      --mono: "Cascadia Code", "JetBrains Mono", Consolas, "Courier New", monospace;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      background: var(--bg);
      color: var(--text);
      font-family: var(--mono);
      line-height: 1.65;
      min-height: 100vh;
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 2rem 1rem;
    }
    .panel {
      max-width: 600px;
      width: 100%;
      background: var(--surface);
      border: 1px solid var(--border-bright);
      border-top: 3px solid var(--inference);
      padding: 1.8rem;
      box-shadow: 0 12px 32px rgba(0, 0, 0, 0.45);
    }
    .kicker {
      font-size: 0.74rem;
      letter-spacing: 0.1em;
      color: var(--inference);
      text-transform: uppercase;
      margin-bottom: 0.6rem;
      font-weight: 700;
    }
    h1 { font-size: 1.35rem; color: var(--heading); margin-bottom: 0.75rem; }
    p { font-size: 0.88rem; color: var(--text-muted); margin-bottom: 1.1rem; }
    .search-row { display: flex; flex-wrap: wrap; gap: 0.5rem; margin-bottom: 1.1rem; }
    input {
      flex: 1 1 220px;
      background: var(--bg);
      color: var(--text);
      border: 1px solid var(--border-bright);
      font-family: var(--mono);
      font-size: 0.84rem;
      padding: 0.5rem 0.75rem;
    }
    input:focus { outline: none; border-color: var(--accent); }
    .btn {
      background: var(--accent-dim);
      color: var(--accent);
      border: 1px solid var(--accent);
      font-family: var(--mono);
      font-size: 0.75rem;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      padding: 0.5rem 0.85rem;
      text-decoration: none;
      cursor: pointer;
    }
    .btn:hover { background: rgba(69, 230, 168, 0.22); }
    .btn-secondary {
      background: var(--surface-alt);
      border-color: var(--border-bright);
    }
    .actions { display: flex; flex-wrap: wrap; gap: 0.55rem; }
  </style>
</head>
<body>
  <main class="panel">
    <div class="kicker">HTTP 404 // ORBITAL TELEMETRY MISS</div>
    <h1>Signal Coordinate Not Found</h1>
    <p>No archived transmission matches this URL. Search the unbroken Sol-3 archive (December 2019 to present) or return to the live relay.</p>
    <form class="search-row" action="/" method="get">
      <input type="search" name="q" placeholder="Search coordinates, events, or dates..." aria-label="Search Directive 88-Alpha archive">
      <button type="submit" class="btn">Search Archive</button>
    </form>
    <div class="actions">
      <a class="btn" href="/">Open Live Archive</a>
      <a class="btn btn-secondary" href="/rss">RSS 2.0 Feed</a>
    </div>
  </main>
</body>
</html>
"""
    not_found_path.write_text(not_found_html, encoding="utf-8")

    headers_content = """/*
  Strict-Transport-Security: max-age=31536000; includeSubDomains
  Content-Security-Policy: default-src 'self'; script-src 'self' 'unsafe-inline' https://static.cloudflareinsights.com; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; font-src 'self' data:; connect-src 'self' https://cloudflareinsights.com; object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'none'; upgrade-insecure-requests
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  X-Frame-Options: DENY
  Permissions-Policy: camera=(), microphone=(), geolocation=()

/
  Cache-Control: public, max-age=300, stale-while-revalidate=3600

/index.html
  Cache-Control: public, max-age=300, stale-while-revalidate=3600

/archive-index.json
  Cache-Control: public, max-age=300, stale-while-revalidate=3600

/directorate
  Cache-Control: public, max-age=300, stale-while-revalidate=3600

/directorate.html
  Cache-Control: public, max-age=300, stale-while-revalidate=3600

/directorate/*
  Cache-Control: public, max-age=300, stale-while-revalidate=3600

/directorate-index.json
  Cache-Control: public, max-age=300, stale-while-revalidate=3600

/feed.xml
  Cache-Control: public, max-age=300, stale-while-revalidate=3600

/rss
  Cache-Control: public, max-age=300, stale-while-revalidate=3600

/rss.html
  Cache-Control: public, max-age=300, stale-while-revalidate=3600

/sitemap.xml
  Cache-Control: public, max-age=3600, stale-while-revalidate=86400

/entry/*
  Cache-Control: public, max-age=1800, stale-while-revalidate=86400

/og-card.jpg
  Cache-Control: public, max-age=86400, stale-while-revalidate=604800

/logo-512.png
  Cache-Control: public, max-age=604800, stale-while-revalidate=2592000

/logo.svg
  Cache-Control: public, max-age=604800, stale-while-revalidate=2592000

/favicon.svg
  Cache-Control: public, max-age=604800, stale-while-revalidate=2592000

/favicon.ico
  Cache-Control: public, max-age=604800, stale-while-revalidate=2592000

/favicon-32x32.png
  Cache-Control: public, max-age=604800, stale-while-revalidate=2592000

/favicon-48x48.png
  Cache-Control: public, max-age=604800, stale-while-revalidate=2592000

/favicon-96x96.png
  Cache-Control: public, max-age=604800, stale-while-revalidate=2592000

/apple-touch-icon.png
  Cache-Control: public, max-age=604800, stale-while-revalidate=2592000

/icon-192.png
  Cache-Control: public, max-age=604800, stale-while-revalidate=2592000

/site.webmanifest
  Cache-Control: public, max-age=86400, stale-while-revalidate=604800

https://:project.pages.dev/*
  X-Robots-Tag: noindex

https://:version.:project.pages.dev/*
  X-Robots-Tag: noindex
"""
    headers_path.write_text(headers_content, encoding="utf-8")

    # Note: Cloudflare Pages automatically serves rss.html at /rss and redirects /rss.html -> /rss (308).
    # Never add `/rss /rss.html 301` here or it creates an infinite redirect loop.
    redirect_lines = [
        "/entry/88.VII.50.5 /entry/88.VII.50.5-01 301",
        "/entry/88.VII.50.5.html /entry/88.VII.50.5-01 301",
        "/feed /feed.xml 301",
    ]
    seen_sources = {"/entry/88.VII.50.5", "/entry/88.VII.50.5.html", "/feed"}
    active_set = active_ids or set()
    if LEGACY_REDIRECTS_PATH.is_file():
        try:
            legacy_map = json.loads(LEGACY_REDIRECTS_PATH.read_text(encoding="utf-8"))
        except Exception:
            legacy_map = {}
        if isinstance(legacy_map, dict):
            for old_id, new_id in sorted(legacy_map.items()):
                old_clean = str(old_id).strip()
                new_clean = str(new_id).strip()
                if not old_clean or not new_clean or old_clean == new_clean or old_clean in active_set:
                    continue
                src_path = f"/entry/{entry_slug(old_clean)}"
                dst_path = f"/entry/{entry_slug(new_clean)}"
                if src_path in seen_sources or src_path == dst_path:
                    continue
                seen_sources.add(src_path)
                redirect_lines.append(f"{src_path} {dst_path} 301")
    redirects_path.write_text("\n".join(redirect_lines) + "\n", encoding="utf-8")


SITE_HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en-AU">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="theme-color" content="#070b0a">
  <title>Directive 88-Alpha · Global News Archive</title>
  <meta name="description" content="Independent, ad-free global news archive from December 2019 to present, distilling daily world events into verified facts and clinical analysis.">
  <meta name="robots" content="max-image-preview:large">
  <meta property="og:site_name" content="Directive 88-Alpha">
  <meta property="og:title" content="Directive 88-Alpha · Global News Archive">
  <meta property="og:description" content="Independent, ad-free global news archive from December 2019 to present, distilling daily world events into verified facts and clinical analysis.">
  <meta property="og:type" content="website">
  <meta property="og:url" content="https://directive88.org/">
  <meta property="og:image" content="https://directive88.org/og-card.jpg">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:image" content="https://directive88.org/og-card.jpg">
  <link rel="canonical" href="https://directive88.org/">
  <link rel="alternate" type="application/rss+xml" title="Directive 88-Alpha Global News Feed" href="./feed.xml">
  <link rel="icon" href="/favicon.ico" sizes="32x32">
  <link rel="icon" type="image/png" sizes="32x32" href="/favicon-32x32.png">
  <link rel="icon" type="image/png" sizes="48x48" href="/favicon-48x48.png">
  <link rel="icon" type="image/png" sizes="96x96" href="/favicon-96x96.png">
  <link rel="icon" type="image/svg+xml" href="/favicon.svg">
  <link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">
  <link rel="manifest" href="/site.webmanifest">
  <link rel="preload" href="./archive-index.json" as="fetch" crossorigin="anonymous">
  <script type="application/ld+json">{"@context":"https://schema.org","@graph":[{"@type":"Organization","@id":"https://directive88.org/#organization","name":"Directive 88-Alpha","url":"https://directive88.org/","logo":{"@type":"ImageObject","url":"https://directive88.org/logo-512.png","width":512,"height":512},"sameAs":["https://github.com/directive88/directive-88-alpha-v3"]},{"@type":"WebSite","@id":"https://directive88.org/#website","name":"Directive 88-Alpha","url":"https://directive88.org/","publisher":{"@id":"https://directive88.org/#organization"},"description":"Independent, ad-free global news archive from December 2019 to present, distilling daily world events into verified facts and clinical analysis.","inLanguage":"en-AU","potentialAction":{"@type":"SearchAction","target":"https://directive88.org/?q={search_term_string}","query-input":"required name=search_term_string"}}]}</script>
  <style>
    :root {
      --bg: #070b0a;
      --surface: #0c1412;
      --surface-alt: #101c19;
      --surface-hover: #142420;
      --inset: #060a09;
      --border: #1e3a32;
      --border-bright: #2e6052;
      --text: #d7e7e0;
      --text-muted: #84a498;
      --accent: #45e6a8;
      --accent-dim: rgba(69, 230, 168, 0.12);
      --cyan: #5fd7e6;
      --cyan-dim: rgba(95, 215, 230, 0.12);
      --inference: #f2c14e;
      --inference-bg: rgba(242, 193, 78, 0.12);
      --heading: #f0faf6;
      --hit-bg: rgba(242, 193, 78, 0.34);
      --hit-text: #fff7d6;
      --link: #66d9ef;
      --mono: "Cascadia Code", "JetBrains Mono", "Fira Code", Consolas, "Courier New", monospace;
    }

    :root[data-theme="amber"] {
      --bg: #0c0804;
      --surface: #140e07;
      --surface-alt: #1b130a;
      --surface-hover: #24190d;
      --inset: #080502;
      --border: #3d2a14;
      --border-bright: #66461f;
      --text: #ead9be;
      --text-muted: #ad926e;
      --heading: #fff4e0;
      --accent: #ffb84d;
      --accent-dim: rgba(255, 184, 77, 0.14);
      --cyan: #f59e0b;
      --cyan-dim: rgba(245, 158, 11, 0.14);
      --inference: #ff8559;
      --inference-bg: rgba(255, 133, 89, 0.14);
      --hit-bg: rgba(255, 184, 77, 0.34);
      --hit-text: #fff7e6;
      --link: #ffd080;
    }

    :root[data-theme="slate"] {
      --bg: #070a10;
      --surface: #0d121d;
      --surface-alt: #131b2b;
      --surface-hover: #192338;
      --inset: #05080d;
      --border: #20304a;
      --border-bright: #334c75;
      --text: #d6e2f5;
      --text-muted: #8ea3c7;
      --heading: #f0f6ff;
      --accent: #7dd3fc;
      --accent-dim: rgba(125, 211, 252, 0.13);
      --cyan: #a78bfa;
      --cyan-dim: rgba(167, 139, 250, 0.13);
      --inference: #fbbf24;
      --inference-bg: rgba(251, 191, 36, 0.13);
      --hit-bg: rgba(251, 191, 36, 0.32);
      --hit-text: #fffbeb;
      --link: #93c5fd;
    }

    :root[data-theme="violet"] {
      --bg: #090612;
      --surface: #120d21;
      --surface-alt: #1a1230;
      --surface-hover: #241942;
      --inset: #06040d;
      --border: #332459;
      --border-bright: #583f96;
      --text: #e3dbf7;
      --text-muted: #a697cc;
      --heading: #f8f5ff;
      --accent: #c084fc;
      --accent-dim: rgba(192, 132, 252, 0.15);
      --cyan: #67e8f9;
      --cyan-dim: rgba(103, 232, 249, 0.14);
      --inference: #fbbf24;
      --inference-bg: rgba(251, 191, 36, 0.14);
      --hit-bg: rgba(192, 132, 252, 0.34);
      --hit-text: #faf5ff;
      --link: #d8b4fe;
    }

    :root[data-theme="dark"] {
      --bg: #0a0a0c;
      --surface: #131317;
      --surface-alt: #1c1c22;
      --surface-hover: #25252d;
      --inset: #070709;
      --border: #2c2c35;
      --border-bright: #4b4b59;
      --text: #e4e4e9;
      --text-muted: #9e9eab;
      --heading: #ffffff;
      --accent: #e4e4e9;
      --accent-dim: rgba(228, 228, 233, 0.12);
      --cyan: #93c5fd;
      --cyan-dim: rgba(147, 197, 253, 0.13);
      --inference: #f5c249;
      --inference-bg: rgba(245, 194, 73, 0.14);
      --hit-bg: rgba(245, 194, 73, 0.32);
      --hit-text: #fffbeb;
      --link: #93c5fd;
    }

    :root[data-theme="manual"] {
      --bg: #f2f3ef;
      --surface: #ffffff;
      --surface-alt: #eaede8;
      --surface-hover: #dfe4dc;
      --inset: #f6f8f5;
      --border: #c6cec8;
      --border-bright: #7d8d84;
      --text: #14201c;
      --text-muted: #42544d;
      --heading: #08120e;
      --accent: #095c3f;
      --accent-dim: rgba(9, 92, 63, 0.11);
      --cyan: #065a70;
      --cyan-dim: rgba(6, 90, 112, 0.11);
      --inference: #8a4b00;
      --inference-bg: rgba(138, 75, 0, 0.11);
      --hit-bg: rgba(217, 140, 0, 0.28);
      --hit-text: #08120e;
      --link: #074f6b;
    }

    :root[data-theme="manual"] body {
      background-image: none !important;
      background-color: var(--bg) !important;
    }

    :root[data-theme="manual"] .station-header,
    :root[data-theme="manual"] .glossary-modal,
    :root[data-theme="manual"] .card,
    :root[data-theme="manual"] .intercept-card,
    :root[data-theme="manual"] .search-console,
    :root[data-theme="manual"] .sidebar-card,
    :root[data-theme="manual"] .orbit-card {
      box-shadow: 0 2px 10px rgba(10, 22, 18, 0.06);
    }

    :root[data-theme="manual"] .inference-para {
      background: #fdf6ea;
      border-left-color: var(--inference);
    }

    :root[data-theme="manual"] .internal-log-panel,
    :root[data-theme="manual"] .intercept-card.kind-internal_log {
      background: #fffcf5;
      border-color: #d9b87a;
    }

    :root[data-theme="manual"] .otd-panel {
      background: #f5fbfc;
      border-color: #8cc2cf;
    }

    :root[data-theme="manual"] .popular-panel,
    :root[data-theme="manual"] .subscribe-panel {
      background: #f4fbf8;
      border-color: #86c2ab;
    }

    :root[data-theme="manual"] .topic-badge {
      background: #e6f4ee;
      border-color: #7ab89f;
      color: var(--accent);
    }

    :root[data-theme="manual"] .tax-term::after {
      background: #ffffff;
      color: var(--text);
      border-color: var(--border-bright);
      box-shadow: 0 10px 26px rgba(10, 22, 18, 0.16);
    }

    :root[data-theme="manual"] .orbit-svg-wrap {
      background: #e9f0ed;
    }

    :root[data-theme="manual"] .orbit-land {
      fill: #d4dfd9;
      stroke: #7a9488;
    }

    :root[data-theme="manual"] .orbit-night {
      fill: rgba(15, 28, 36, 0.22);
    }

    * {
      box-sizing: border-box;
      margin: 0;
      padding: 0;
    }

    body {
      background-color: var(--bg);
      background-image:
        radial-gradient(circle at top center, rgba(69, 230, 168, 0.06), transparent 60%),
        linear-gradient(rgba(69, 230, 168, 0.025) 1px, transparent 1px);
      background-size: 100% 100%, 100% 4px;
      color: var(--text);
      font-family: var(--mono);
      line-height: 1.65;
      min-height: 100vh;
      padding: 2rem 1rem 4rem;
    }

    body.no-scanlines {
      background-image: radial-gradient(circle at top center, rgba(69, 230, 168, 0.045), transparent 60%);
      background-size: 100% 100%;
    }

    body.font-sans .intercept-para,
    body.font-sans .card-title,
    body.font-sans .internal-log-title,
    body.font-sans .station-subtitle,
    body.font-sans .otd-headline {
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, Helvetica, Arial, sans-serif;
      letter-spacing: 0.005em;
    }

    body.text-large .intercept-para {
      font-size: 1.06rem;
      line-height: 1.78;
    }

    body.text-large .card-title {
      font-size: 1.12rem;
    }

    .terminal-shell {
      max-width: 1200px;
      margin: 0 auto;
    }

    .station-header {
      background: var(--surface);
      border: 1px solid var(--border-bright);
      border-top: 3px solid var(--accent);
      padding: 1.15rem 1.45rem;
      margin-bottom: 1.1rem;
      box-shadow: 0 12px 32px rgba(0, 0, 0, 0.45);
    }

    .telemetry-strip {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 0.45rem 1.1rem;
      border-top: 1px solid var(--border);
      padding-top: 0.7rem;
      margin-top: 0.75rem;
      font-size: 0.74rem;
      color: var(--text-muted);
    }

    .telemetry-strip strong {
      color: var(--heading);
      font-weight: 600;
    }

    .workspace-grid {
      display: grid;
      grid-template-columns: minmax(0, 1fr) 330px;
      gap: 1.35rem;
      align-items: start;
    }

    .main-column {
      min-width: 0;
    }

    .orbital-sidebar {
      display: flex;
      flex-direction: column;
      gap: 1rem;
    }

    .orbital-sidebar .internal-log-panel,
    .orbital-sidebar .subscribe-panel,
    .orbital-sidebar .otd-panel,
    .orbital-sidebar .popular-panel {
      margin-bottom: 0;
      padding: 0.95rem 1.05rem;
    }

    .orbital-sidebar .subscribe-form {
      display: flex;
      flex-direction: column;
      align-items: stretch;
      gap: 0.5rem;
    }

    .orbital-sidebar .subscribe-input,
    .orbital-sidebar .subscribe-submit {
      width: 100%;
      min-width: 0;
      flex: none;
    }

    .orbital-sidebar .internal-log-header,
    .orbital-sidebar .otd-header {
      flex-wrap: nowrap;
      align-items: center;
      gap: 0.5rem;
    }

    .orbital-sidebar .internal-log-toggle {
      flex-shrink: 0;
    }

    .orbital-sidebar .otd-kicker {
      font-size: 0.7rem;
      line-height: 1.3;
    }

    .advanced-filters-drawer .controls-grid {
      grid-template-columns: repeat(5, minmax(0, 1fr));
      gap: 0.55rem;
    }

    .advanced-filters-drawer .control-select,
    .advanced-filters-drawer .control-date {
      height: 36px;
      line-height: 1.2;
      width: 100%;
      min-width: 0;
      padding: 0 0.55rem;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }

    @media (max-width: 860px) {
      .advanced-filters-drawer .controls-grid {
        grid-template-columns: repeat(2, minmax(0, 1fr));
      }

      .advanced-filters-drawer .control-field:last-child {
        grid-column: 1 / -1;
      }
    }

    .sidebar-card {
      background: var(--surface);
      border: 1px solid var(--border);
      padding: 0.95rem 1.05rem;
    }

    .sidebar-card-title {
      font-size: 0.7rem;
      letter-spacing: 0.09em;
      text-transform: uppercase;
      color: var(--accent);
      font-weight: 700;
      margin-bottom: 0.6rem;
    }

    .sidebar-actions-stack {
      display: flex;
      flex-direction: column;
      gap: 0.45rem;
    }

    .sidebar-actions-stack button,
    .sidebar-actions-stack a {
      width: 100%;
      text-align: left;
    }

    .advanced-filters-drawer {
      display: none;
      margin-top: 0.85rem;
      padding-top: 0.85rem;
      border-top: 1px dashed var(--border);
    }

    .advanced-filters-drawer.open {
      display: block;
    }

    .filters-toggle-btn {
      background: var(--surface-alt);
      color: var(--text);
      border: 1px solid var(--border-bright);
      font-family: var(--mono);
      font-size: 0.78rem;
      padding: 0 0.9rem;
      cursor: pointer;
      white-space: nowrap;
      text-transform: uppercase;
      letter-spacing: 0.05em;
    }

    .filters-toggle-btn:hover,
    .filters-toggle-btn.active {
      background: var(--accent-dim);
      border-color: var(--accent);
      color: var(--accent);
    }

    .intercept-card.kind-daily_digest {
      border-left-color: var(--cyan);
      background: linear-gradient(90deg, rgba(95, 215, 230, 0.055), var(--surface) 38%);
    }

    .kind-daily_digest .log-id {
      background: var(--cyan-dim);
      color: var(--cyan);
      border-color: rgba(95, 215, 230, 0.4);
    }

    .card-title a {
      color: inherit;
      text-decoration: none;
    }

    .card-title a:hover {
      color: var(--accent);
    }

    .status-bar {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 0.75rem;
      font-size: 0.78rem;
      letter-spacing: 0.08em;
      color: var(--accent);
      margin-bottom: 0.85rem;
      text-transform: uppercase;
    }

    .status-indicator {
      display: inline-flex;
      align-items: center;
      gap: 0.5rem;
    }

    .pulse-dot {
      width: 8px;
      height: 8px;
      border-radius: 50%;
      background: var(--accent);
      box-shadow: 0 0 8px var(--accent);
      display: inline-block;
    }

    .station-brand-row {
      display: flex;
      align-items: center;
      gap: 0.72rem;
      margin-bottom: 0.38rem;
    }

    .station-logo {
      width: 42px;
      height: 42px;
      border-radius: 8px;
      border: 1px solid var(--border-bright);
      flex-shrink: 0;
      box-shadow: 0 0 14px rgba(69, 230, 168, 0.14);
    }

    .station-title {
      font-size: clamp(1.35rem, 3vw, 1.9rem);
      font-weight: 700;
      letter-spacing: 0.06em;
      color: var(--heading);
      margin-bottom: 0;
    }

    .station-subtitle {
      font-size: 0.88rem;
      color: var(--text-muted);
      margin-bottom: 1.15rem;
    }

    .telemetry-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
      gap: 0.75rem;
      border-top: 1px solid var(--border);
      padding-top: 1rem;
    }

    .telemetry-cell {
      background: var(--surface-alt);
      border: 1px solid var(--border);
      padding: 0.65rem 0.85rem;
    }

    .telemetry-label {
      display: block;
      font-size: 0.7rem;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      color: var(--text-muted);
      margin-bottom: 0.2rem;
    }

    .telemetry-value {
      font-size: 0.86rem;
      color: var(--heading);
      word-break: break-word;
    }

    /* Featured Latest Observer Internal Log Panel */
    .internal-log-panel {
      background: linear-gradient(135deg, rgba(242, 193, 78, 0.075), var(--surface) 45%);
      border: 1px solid rgba(242, 193, 78, 0.38);
      border-top: 3px solid var(--inference);
      padding: 1.25rem 1.45rem;
      margin-bottom: 1.5rem;
      box-shadow: 0 10px 26px rgba(0, 0, 0, 0.35);
    }

    .internal-log-header {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 0.65rem;
      padding-bottom: 0.75rem;
      margin-bottom: 0.9rem;
      border-bottom: 1px dashed rgba(242, 193, 78, 0.28);
    }

    .internal-log-eyebrow {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 0.5rem;
    }

    .internal-log-kicker {
      font-size: 0.74rem;
      letter-spacing: 0.1em;
      text-transform: uppercase;
      color: var(--inference);
      font-weight: 700;
    }

    .status-pill {
      font-size: 0.68rem;
      letter-spacing: 0.06em;
      text-transform: uppercase;
      color: var(--inference);
      background: var(--inference-bg);
      border: 1px solid rgba(242, 193, 78, 0.42);
      padding: 0.14rem 0.48rem;
    }

    .internal-log-actions {
      display: flex;
      flex-wrap: wrap;
      gap: 0.45rem;
      align-items: center;
    }

    .internal-log-btn {
      background: var(--inference-bg);
      color: var(--inference);
      border: 1px solid rgba(242, 193, 78, 0.45);
      font-family: var(--mono);
      font-size: 0.73rem;
      padding: 0.28rem 0.68rem;
      cursor: pointer;
      letter-spacing: 0.04em;
      transition: background 0.15s ease, border-color 0.15s ease;
    }

    .internal-log-btn:hover,
    .internal-log-btn.active {
      background: rgba(242, 193, 78, 0.24);
      border-color: var(--inference);
    }

    .internal-log-toggle {
      background: transparent;
      color: var(--text-muted);
      border: 1px solid var(--border);
      font-family: var(--mono);
      font-size: 0.72rem;
      padding: 0.28rem 0.6rem;
      cursor: pointer;
    }

    .internal-log-toggle:hover {
      color: var(--text);
      border-color: var(--border-bright);
    }

    .internal-log-meta-line {
      font-size: 0.78rem;
      color: var(--text-muted);
      margin-bottom: 0.65rem;
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      gap: 0.4rem;
    }

    .internal-log-title {
      font-size: 1rem;
      font-weight: 700;
      color: #fff6dc;
      margin-bottom: 0.7rem;
    }

    .internal-log-body.collapsed {
      display: none;
    }

    .internal-log-footer {
      margin-top: 0.9rem;
      padding-top: 0.65rem;
      border-top: 1px solid rgba(242, 193, 78, 0.2);
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      gap: 0.45rem;
      font-size: 0.72rem;
      color: var(--text-muted);
    }

    /* Archive Search Console */
    .search-console {
      background: var(--surface);
      border: 1px solid var(--border-bright);
      padding: 1.25rem 1.4rem;
      margin-bottom: 1.5rem;
      box-shadow: 0 10px 26px rgba(0, 0, 0, 0.35);
    }

    .console-header {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 0.75rem;
      margin-bottom: 0.9rem;
    }

    .console-actions {
      display: flex;
      flex-wrap: wrap;
      gap: 0.45rem;
      align-items: center;
    }

    .console-title {
      font-size: 0.8rem;
      letter-spacing: 0.1em;
      text-transform: uppercase;
      color: var(--accent);
      font-weight: 700;
    }

    .quick-jump-btn {
      background: var(--cyan-dim);
      color: var(--cyan);
      border: 1px solid rgba(95, 215, 230, 0.45);
      font-family: var(--mono);
      font-size: 0.74rem;
      padding: 0.3rem 0.7rem;
      cursor: pointer;
      letter-spacing: 0.04em;
      transition: background 0.15s ease, border-color 0.15s ease;
    }

    .quick-jump-btn:hover {
      background: rgba(95, 215, 230, 0.22);
      border-color: var(--cyan);
    }

    .search-input-row {
      display: flex;
      gap: 0.5rem;
      margin-bottom: 0.9rem;
      position: relative;
    }

    .search-input-wrap {
      flex: 1;
      position: relative;
      display: flex;
      align-items: center;
    }

    .search-prompt {
      position: absolute;
      left: 0.85rem;
      color: var(--accent);
      font-weight: 700;
      pointer-events: none;
      font-size: 0.92rem;
    }

    .search-input {
      width: 100%;
      background: var(--inset);
      color: var(--heading);
      border: 1px solid var(--border-bright);
      font-family: var(--mono);
      font-size: 0.9rem;
      padding: 0.7rem 2.4rem 0.7rem 2.1rem;
      outline: none;
      transition: border-color 0.15s ease, box-shadow 0.15s ease;
    }

    .search-input:focus {
      border-color: var(--accent);
      box-shadow: 0 0 0 2px rgba(69, 230, 168, 0.16);
    }

    .search-input::placeholder {
      color: #5b786d;
    }

    .clear-query-btn {
      position: absolute;
      right: 0.55rem;
      background: transparent;
      border: none;
      color: var(--text-muted);
      font-family: var(--mono);
      font-size: 0.85rem;
      cursor: pointer;
      padding: 0.2rem 0.4rem;
      display: none;
    }

    .clear-query-btn.visible {
      display: inline-block;
    }

    .clear-query-btn:hover {
      color: var(--heading);
    }

    .filter-section-label {
      font-size: 0.7rem;
      text-transform: uppercase;
      letter-spacing: 0.09em;
      color: var(--text-muted);
      margin-bottom: 0.45rem;
      display: block;
    }

    .epoch-pills {
      display: flex;
      flex-wrap: wrap;
      gap: 0.42rem;
      margin-bottom: 0.95rem;
    }

    .pill-btn {
      background: var(--surface-alt);
      color: var(--text-muted);
      border: 1px solid var(--border);
      font-family: var(--mono);
      font-size: 0.75rem;
      padding: 0.34rem 0.65rem;
      cursor: pointer;
      transition: all 0.15s ease;
      display: inline-flex;
      align-items: center;
      gap: 0.35rem;
    }

    .pill-btn:hover {
      border-color: var(--border-bright);
      color: var(--text);
      background: var(--surface-hover);
    }

    .pill-btn.active {
      background: var(--accent-dim);
      border-color: var(--accent);
      color: var(--accent);
      font-weight: 700;
    }

    .pill-count {
      font-size: 0.68rem;
      opacity: 0.8;
    }

    .controls-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(165px, 1fr));
      gap: 0.65rem;
      margin-bottom: 0.95rem;
    }

    .control-field {
      display: flex;
      flex-direction: column;
      gap: 0.25rem;
    }

    .control-field label {
      font-size: 0.69rem;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      color: var(--text-muted);
    }

    .control-select,
    .control-date {
      background: var(--inset);
      color: var(--text);
      border: 1px solid var(--border);
      font-family: var(--mono);
      font-size: 0.8rem;
      padding: 0.45rem 0.6rem;
      outline: none;
      color-scheme: dark;
    }

    .control-select:focus,
    .control-date:focus {
      border-color: var(--accent);
    }

    .filter-actions-row {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: flex-end;
      gap: 0.4rem;
      padding-top: 0.75rem;
      border-top: 1px dashed var(--border);
    }

    .reset-btn {
      margin-left: auto;
      background: transparent;
      color: var(--inference);
      border: 1px solid rgba(242, 193, 78, 0.4);
      font-family: var(--mono);
      font-size: 0.72rem;
      padding: 0.24rem 0.65rem;
      cursor: pointer;
    }

    .reset-btn:hover {
      background: var(--inference-bg);
      border-color: var(--inference);
    }

    .epoch-banner {
      background: var(--surface-alt);
      border: 1px solid var(--border-bright);
      border-left: 3px solid var(--cyan);
      padding: 0.95rem 1.15rem;
      margin-bottom: 1.15rem;
      display: none;
    }

    .epoch-banner.visible {
      display: block;
    }

    .epoch-banner-title {
      font-size: 0.9rem;
      font-weight: 700;
      color: var(--cyan);
      margin-bottom: 0.25rem;
    }

    .epoch-banner-subject {
      font-size: 0.84rem;
      color: var(--text-muted);
    }

    .feed-section-header {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: baseline;
      gap: 0.5rem;
      border-bottom: 1px solid var(--border);
      padding-bottom: 0.55rem;
      margin-bottom: 1.2rem;
      font-size: 0.8rem;
      letter-spacing: 0.06em;
      color: var(--text-muted);
      text-transform: uppercase;
    }

    .results-count strong {
      color: var(--accent);
    }

    .intercept-feed {
      display: flex;
      flex-direction: column;
      gap: 1.15rem;
    }

    .intercept-card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-left: 3px solid var(--accent);
      padding: 1.25rem 1.45rem;
      transition: border-color 0.2s ease;
    }

    .intercept-card:hover {
      border-color: var(--border-bright);
    }

    .intercept-card.kind-internal_log {
      border-left-color: var(--inference);
      background: linear-gradient(90deg, rgba(242, 193, 78, 0.045), var(--surface) 38%);
    }

    .intercept-card.kind-protocol {
      border-left-color: var(--cyan);
      border-top: 1px solid var(--border-bright);
      background: linear-gradient(90deg, rgba(95, 215, 230, 0.05), var(--surface) 38%);
    }

    .card-meta {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 0.5rem;
      padding-bottom: 0.7rem;
      margin-bottom: 0.9rem;
      border-bottom: 1px dashed var(--border);
      font-size: 0.78rem;
    }

    .meta-left {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 0.45rem;
    }

    .log-id {
      background: var(--accent-dim);
      color: var(--accent);
      border: 1px solid var(--border-bright);
      padding: 0.14rem 0.48rem;
      font-weight: 700;
      letter-spacing: 0.05em;
    }

    .kind-protocol .log-id {
      background: var(--cyan-dim);
      color: var(--cyan);
      border-color: rgba(95, 215, 230, 0.35);
    }

    .kind-internal_log .log-id {
      background: var(--inference-bg);
      color: var(--inference);
      border-color: rgba(242, 193, 78, 0.4);
    }

    .kind-badge {
      font-size: 0.68rem;
      text-transform: uppercase;
      letter-spacing: 0.07em;
      padding: 0.14rem 0.42rem;
      border: 1px solid var(--border);
      color: var(--text-muted);
    }

    .log-time {
      color: var(--text-muted);
      letter-spacing: 0.03em;
    }

    .card-context {
      font-size: 0.76rem;
      color: var(--text-muted);
      margin-bottom: 0.55rem;
      display: flex;
      flex-wrap: wrap;
      gap: 0.4rem;
      align-items: center;
    }

    .card-title {
      font-size: 0.96rem;
      font-weight: 700;
      color: var(--heading);
      margin-bottom: 0.65rem;
    }

    .intercept-para {
      font-size: 0.92rem;
      margin-bottom: 0.85rem;
      color: var(--text);
      white-space: pre-line;
    }

    .intercept-para:last-child {
      margin-bottom: 0;
    }

    .inference-para {
      background: rgba(242, 193, 78, 0.045);
      border-left: 2px solid var(--inference);
      padding: 0.65rem 0.85rem;
    }

    .inference-tag {
      display: inline-block;
      color: var(--inference);
      background: var(--inference-bg);
      padding: 0.02rem 0.35rem;
      border-radius: 2px;
      font-weight: 700;
      font-size: 0.85em;
      letter-spacing: 0.02em;
    }

    mark.search-hit {
      background: var(--hit-bg);
      color: var(--hit-text);
      padding: 0 0.15rem;
      border-radius: 2px;
    }

    .card-tags {
      display: flex;
      flex-wrap: wrap;
      gap: 0.35rem;
      margin-top: 0.85rem;
    }

    .signals-block {
      margin-top: 0.95rem;
      padding-top: 0.8rem;
      border-top: 1px solid var(--border);
    }

    .signals-heading {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 0.45rem;
      font-size: 0.72rem;
      letter-spacing: 0.1em;
      color: var(--accent);
      margin-bottom: 0.4rem;
      font-weight: 700;
    }
    .signal-meter {
      display: inline-flex;
      align-items: center;
      gap: 0.42rem;
      font-size: 0.66rem;
      letter-spacing: 0.06em;
      color: var(--text-muted);
      font-weight: 600;
      text-transform: uppercase;
    }
    .sig-bars {
      display: inline-flex;
      align-items: flex-end;
      gap: 2px;
      height: 12px;
    }
    .sig-bars i {
      display: block;
      width: 3px;
      border-radius: 1px;
      background: var(--border-bright);
    }
    .sig-bars i:nth-child(1) { height: 4px; }
    .sig-bars i:nth-child(2) { height: 7px; }
    .sig-bars i:nth-child(3) { height: 10px; }
    .sig-bars i:nth-child(4) { height: 12px; }
    .sig-bars i.on {
      background: var(--accent);
      box-shadow: 0 0 5px var(--accent-dim);
    }
    .hud-frame {
      position: relative;
    }
    .hud-frame::before,
    .hud-frame::after {
      content: "";
      position: absolute;
      width: 9px;
      height: 9px;
      pointer-events: none;
      border-color: var(--accent);
      opacity: 0.55;
    }
    .hud-frame::before {
      bottom: -1px;
      left: -1px;
      border-bottom: 2px solid var(--accent);
      border-left: 2px solid var(--accent);
    }
    .hud-frame::after {
      bottom: -1px;
      right: -1px;
      border-bottom: 2px solid var(--accent);
      border-right: 2px solid var(--accent);
    }
    /* Mission Control Sol-3 Orbital Track Instrument */
    .orbit-card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-top: 2px solid var(--cyan);
      padding: 0.9rem 1rem;
    }
    .orbit-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 0.4rem;
      margin-bottom: 0.5rem;
      font-size: 0.68rem;
      letter-spacing: 0.09em;
      text-transform: uppercase;
      color: var(--cyan);
      font-weight: 700;
    }
    .orbit-header-right {
      display: inline-flex;
      align-items: center;
      gap: 0.35rem;
    }
    .orbit-num {
      font-size: 0.62rem;
      color: var(--text-muted);
      font-weight: 600;
      letter-spacing: 0.05em;
    }
    .orbit-phase-badge {
      font-size: 0.6rem;
      letter-spacing: 0.08em;
      padding: 0.1rem 0.4rem;
      border: 1px solid var(--border-bright);
      background: var(--accent-dim);
      color: var(--accent);
      font-weight: 700;
    }
    .orbit-phase-badge.eclipse {
      background: var(--cyan-dim);
      color: var(--cyan);
    }
    .orbit-svg-wrap {
      background: radial-gradient(ellipse at 50% 45%, var(--surface-alt) 0%, var(--inset) 85%);
      border: 1px solid var(--border-bright);
      padding: 0;
      margin-bottom: 0.5rem;
      overflow: hidden;
      position: relative;
      cursor: crosshair;
    }
    .orbit-svg {
      display: block;
      width: 100%;
      height: auto;
    }
    .orbit-land {
      fill: var(--surface-hover);
      stroke: var(--border-bright);
      stroke-width: 0.65;
      stroke-linejoin: round;
    }
    .orbit-grid {
      stroke: var(--border);
      stroke-width: 0.4;
      fill: none;
      opacity: 0.6;
    }
    .orbit-equator {
      stroke: var(--border-bright);
      stroke-width: 0.6;
      stroke-dasharray: 3 3;
      opacity: 0.78;
    }
    .orbit-tropic {
      stroke: var(--border);
      stroke-width: 0.38;
      stroke-dasharray: 2 3;
      opacity: 0.5;
    }
    .orbit-label {
      fill: var(--text-muted);
      font-family: var(--mono);
      font-size: 5.5px;
      letter-spacing: 0.06em;
      opacity: 0.75;
      user-select: none;
    }
    .orbit-twilight {
      fill: rgba(2, 6, 14, 0.22);
      stroke: var(--cyan);
      stroke-opacity: 0.28;
      stroke-width: 0.55;
    }
    .orbit-night {
      fill: rgba(2, 5, 12, 0.34);
      stroke: none;
    }
    :root[data-theme="manual"] .orbit-svg-wrap {
      background: radial-gradient(ellipse at 50% 45%, #edf4f1 0%, #dce7e2 90%);
    }
    :root[data-theme="manual"] .orbit-land {
      fill: #c7d6ce;
      stroke: #6f8a7d;
    }
    :root[data-theme="manual"] .orbit-twilight {
      fill: rgba(12, 28, 38, 0.11);
      stroke: rgba(6, 90, 112, 0.35);
    }
    :root[data-theme="manual"] .orbit-night {
      fill: rgba(12, 24, 34, 0.16);
    }
    :root[data-theme="manual"] .orbit-path-next,
    :root[data-theme="manual"] .orbit-sat-group {
      filter: none;
    }
    .orbit-sun-ring {
      fill: none;
      stroke: var(--inference);
      stroke-width: 0.65;
      opacity: 0.65;
    }
    .orbit-sun-dot {
      fill: var(--inference);
      opacity: 0.9;
    }
    .orbit-footprint {
      fill: var(--accent-dim);
      stroke: var(--accent);
      stroke-width: 0.75;
      stroke-dasharray: 2.5 2;
      opacity: 0.9;
    }
    .orbit-nadir {
      fill: none;
      stroke: var(--accent);
      stroke-width: 0.6;
      opacity: 0.65;
    }
    .orbit-path-past {
      fill: none;
      stroke: var(--cyan);
      stroke-width: 1.05;
      stroke-dasharray: 2.5 2.5;
      opacity: 0.62;
    }
    .orbit-path-next {
      fill: none;
      stroke: var(--accent);
      stroke-width: 1.5;
      opacity: 0.95;
      filter: url(#orb-glow);
    }
    .orbit-tick-dot {
      fill: var(--surface);
      stroke: var(--accent);
      stroke-width: 0.9;
    }
    .orbit-tick-label {
      fill: var(--accent);
      font-family: var(--mono);
      font-size: 5.5px;
      font-weight: 700;
      letter-spacing: 0.04em;
      user-select: none;
    }
    .orbit-sat-group {
      filter: url(#orb-glow);
    }
    .orbit-sat-ping {
      fill: none;
      stroke: var(--inference);
      stroke-width: 0.9;
      opacity: 0.75;
      transform-box: fill-box;
      transform-origin: center;
      animation: orbit-ping 2.8s ease-out infinite;
    }
    @keyframes orbit-ping {
      0% { transform: scale(0.7); opacity: 0.85; }
      100% { transform: scale(2.4); opacity: 0; }
    }
    @media (prefers-reduced-motion: reduce) {
      .orbit-sat-ping { animation: none; opacity: 0.45; }
    }
    .orbit-sat-chevron {
      fill: var(--inference);
      stroke: var(--bg);
      stroke-width: 0.45;
    }
    .orbit-sat-ring {
      fill: none;
      stroke: var(--inference);
      stroke-width: 0.95;
      opacity: 0.85;
    }
    .orbit-hover-cross {
      stroke: var(--cyan);
      stroke-width: 0.45;
      stroke-dasharray: 2 2;
      opacity: 0;
      pointer-events: none;
    }
    .orbit-svg-wrap.hovering .orbit-hover-cross {
      opacity: 0.65;
    }
    .orbit-meta-rows {
      display: flex;
      flex-direction: column;
      gap: 0.24rem;
    }
    .orbit-footer {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 0.25rem 0.5rem;
      font-size: 0.66rem;
      letter-spacing: 0.04em;
      color: var(--text-muted);
    }
    .orbit-footer strong {
      color: var(--heading);
      font-weight: 600;
    }
    .orbit-sector {
      color: var(--accent);
      font-weight: 700;
      letter-spacing: 0.06em;
      text-transform: uppercase;
      font-size: 0.64rem;
    }

    .signals-list {
      list-style: none;
      display: flex;
      flex-direction: column;
      gap: 0.3rem;
      font-size: 0.8rem;
    }

    .signals-list li {
      color: var(--text-muted);
      word-break: break-word;
    }

    .sig-outlet {
      color: var(--text);
      font-weight: 600;
    }

    .signals-list a {
      color: var(--link);
      text-decoration: none;
    }

    .signals-list a:hover {
      text-decoration: underline;
    }

    .pagination-bar {
      display: flex;
      flex-wrap: wrap;
      justify-content: center;
      gap: 0.75rem;
      margin-top: 1.5rem;
    }

    .load-more-btn {
      background: var(--surface-alt);
      color: var(--accent);
      border: 1px solid var(--border-bright);
      font-family: var(--mono);
      font-size: 0.82rem;
      padding: 0.6rem 1.25rem;
      cursor: pointer;
      letter-spacing: 0.05em;
      text-transform: uppercase;
    }

    .load-more-btn:hover {
      background: var(--accent-dim);
      border-color: var(--accent);
    }

    .empty-state {
      color: var(--text-muted);
      text-align: center;
      padding: 2.5rem 1.5rem;
    }

    .station-footer {
      margin-top: 2.5rem;
      padding-top: 1rem;
      border-top: 1px solid var(--border);
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      gap: 0.5rem;
      font-size: 0.76rem;
      color: var(--text-muted);
    }

    .station-footer a {
      color: var(--accent);
      text-decoration: none;
    }

    .station-footer a:hover {
      text-decoration: underline;
    }

    .header-utilities {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 0.5rem;
    }

    .util-btn {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      height: 28px;
      line-height: 1;
      background: var(--surface-alt);
      color: var(--accent);
      border: 1px solid var(--border-bright);
      font-family: var(--mono);
      font-size: 0.72rem;
      padding: 0 0.65rem;
      cursor: pointer;
      text-decoration: none;
      white-space: nowrap;
      letter-spacing: 0.05em;
      text-transform: uppercase;
      transition: background 0.15s ease, border-color 0.15s ease;
    }

    .util-btn:hover {
      background: var(--accent-dim);
      border-color: var(--accent);
    }

    .view-switcher {
      display: inline-flex;
      border: 1px solid var(--border-bright);
      background: var(--inset);
    }

    .view-btn {
      background: transparent;
      color: var(--text-muted);
      border: none;
      font-family: var(--mono);
      font-size: 0.73rem;
      padding: 0.28rem 0.65rem;
      cursor: pointer;
      text-transform: uppercase;
      letter-spacing: 0.05em;
    }

    .view-btn.active {
      background: var(--accent-dim);
      color: var(--accent);
      font-weight: 700;
    }

    .meta-right {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 0.4rem;
    }

    .log-time {
      white-space: nowrap;
    }

    .share-btn {
      display: inline-flex;
      align-items: center;
      background: transparent;
      color: var(--text-muted);
      border: 1px solid var(--border);
      font-family: var(--mono);
      font-size: 0.68rem;
      line-height: 1;
      padding: 0.24rem 0.48rem;
      cursor: pointer;
      white-space: nowrap;
      text-transform: uppercase;
      letter-spacing: 0.04em;
    }

    .share-btn:hover {
      border-color: var(--accent);
      color: var(--accent);
    }

    .log-id-btn {
      cursor: pointer;
      font-family: var(--mono);
      font-size: inherit;
    }

    .topic-badge {
      font-size: 0.68rem;
      color: var(--accent);
      background: var(--accent-dim);
      border: 1px solid var(--border-bright);
      padding: 0.1rem 0.42rem;
      cursor: pointer;
      font-family: var(--mono);
    }

    .topic-badge:hover {
      border-color: var(--accent);
      background: var(--accent-dim);
    }

    .focus-banner {
      background: var(--accent-dim);
      border: 1px solid var(--accent);
      padding: 0.7rem 1rem;
      margin-bottom: 1.15rem;
      display: none;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 0.6rem;
      font-size: 0.82rem;
      color: var(--heading);
    }

    .focus-banner.visible {
      display: flex;
    }

    /* Daily Briefing Grouped View */
    .briefing-day {
      background: var(--surface);
      border: 1px solid var(--border-bright);
      border-top: 2px solid var(--accent);
      padding: 1.15rem 1.35rem;
    }

    .briefing-day-header {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 0.5rem;
      padding-bottom: 0.7rem;
      margin-bottom: 0.85rem;
      border-bottom: 1px dashed var(--border);
    }

    .briefing-day-title {
      font-size: 0.96rem;
      font-weight: 700;
      color: var(--heading);
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 0.5rem;
    }

    .briefing-headlines {
      list-style: none;
      display: flex;
      flex-direction: column;
      gap: 0.4rem;
      margin-bottom: 0.85rem;
      font-size: 0.85rem;
    }

    .briefing-headlines li {
      color: var(--text);
      padding-left: 0.9rem;
      position: relative;
    }

    .briefing-headlines li::before {
      content: "›";
      position: absolute;
      left: 0;
      color: var(--accent);
      font-weight: 700;
    }

    .briefing-hl-code {
      color: var(--accent);
      font-size: 0.76rem;
      margin-right: 0.4rem;
    }

    .briefing-entries {
      display: flex;
      flex-direction: column;
      gap: 0.9rem;
      margin-top: 0.9rem;
      padding-top: 0.9rem;
      border-top: 1px solid var(--border);
    }

    .briefing-entries.collapsed {
      display: none;
    }

    /* Taxonomy Hover Tooltips */
    .tax-term {
      border-bottom: 1px dotted var(--cyan);
      color: #e6f7f2;
      position: relative;
      cursor: help;
    }

    .tax-term:hover::after,
    .tax-term:focus::after {
      content: attr(data-def);
      position: absolute;
      left: 0;
      bottom: calc(100% + 6px);
      width: max-content;
      max-width: 280px;
      background: var(--inset);
      color: #e8faf4;
      border: 1px solid var(--cyan);
      padding: 0.45rem 0.65rem;
      font-size: 0.74rem;
      line-height: 1.4;
      z-index: 40;
      box-shadow: 0 8px 20px rgba(0, 0, 0, 0.6);
      pointer-events: none;
      white-space: normal;
    }

    /* Glossary Modal */
    .modal-backdrop {
      position: fixed;
      inset: 0;
      background: rgba(3, 6, 5, 0.82);
      display: none;
      align-items: center;
      justify-content: center;
      padding: 1.5rem 1rem;
      z-index: 100;
    }

    .modal-backdrop.open {
      display: flex;
    }

    .glossary-modal {
      background: var(--surface);
      border: 1px solid var(--border-bright);
      border-top: 3px solid var(--accent);
      max-width: 760px;
      width: 100%;
      max-height: calc(100vh - 3rem);
      overflow-y: auto;
      padding: 1.4rem 1.6rem;
      box-shadow: 0 18px 48px rgba(0, 0, 0, 0.7);
      scrollbar-width: thin;
      scrollbar-color: var(--border-bright) var(--bg);
    }

    .glossary-modal::-webkit-scrollbar,
    .epoch-pills::-webkit-scrollbar {
      width: 6px;
      height: 6px;
    }

    .glossary-modal::-webkit-scrollbar-track,
    .epoch-pills::-webkit-scrollbar-track {
      background: var(--bg);
    }

    .glossary-modal::-webkit-scrollbar-thumb,
    .epoch-pills::-webkit-scrollbar-thumb {
      background: var(--border-bright);
      border-radius: 3px;
    }

    .glossary-modal-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 0.75rem;
      padding-bottom: 0.75rem;
      margin-bottom: 1rem;
      border-bottom: 1px solid var(--border);
    }

    .glossary-modal-title {
      font-size: 1rem;
      font-weight: 700;
      color: var(--accent);
      letter-spacing: 0.06em;
      text-transform: uppercase;
    }

    .glossary-intro {
      font-size: 0.85rem;
      color: var(--text-muted);
      margin-bottom: 1rem;
    }

    .glossary-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
      gap: 0.7rem;
      margin-bottom: 1rem;
    }

    .glossary-item {
      background: var(--surface-alt);
      border: 1px solid var(--border);
      padding: 0.7rem 0.85rem;
    }

    .glossary-term {
      font-size: 0.84rem;
      font-weight: 700;
      color: var(--cyan);
      margin-bottom: 0.15rem;
    }

    .glossary-equiv {
      font-size: 0.72rem;
      color: var(--inference);
      text-transform: uppercase;
      letter-spacing: 0.05em;
      margin-bottom: 0.25rem;
    }

    .glossary-desc {
      font-size: 0.8rem;
      color: var(--text);
    }

    /* Reader Preferences Bar */
    .reader-prefs-bar {
      display: none;
      flex-wrap: wrap;
      align-items: center;
      gap: 0.65rem;
      margin-top: 0.9rem;
      padding-top: 0.85rem;
      border-top: 1px dashed var(--border);
      font-size: 0.74rem;
      color: var(--text-muted);
    }

    .reader-prefs-bar.open {
      display: flex;
    }

    .pref-group {
      display: inline-flex;
      align-items: center;
      gap: 0.35rem;
    }

    .pref-btn {
      background: var(--inset);
      color: var(--text-muted);
      border: 1px solid var(--border);
      font-family: var(--mono);
      font-size: 0.71rem;
      padding: 0.22rem 0.55rem;
      cursor: pointer;
    }

    .pref-btn.active {
      background: var(--accent-dim);
      border-color: var(--accent);
      color: var(--accent);
      font-weight: 700;
    }

    /* Planetary Telemetry Visual Chart Panel */
    .telemetry-panel {
      display: none;
      background: var(--surface);
      border: 1px solid var(--border-bright);
      border-top: 3px solid var(--cyan);
      padding: 1.25rem 1.45rem;
      margin-bottom: 1.5rem;
      box-shadow: 0 10px 26px rgba(0, 0, 0, 0.35);
    }

    .telemetry-panel.open {
      display: block;
    }

    .telemetry-panel-header {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 0.5rem;
      padding-bottom: 0.7rem;
      margin-bottom: 0.9rem;
      border-bottom: 1px dashed var(--border);
    }

    .telemetry-panel-title {
      font-size: 0.78rem;
      letter-spacing: 0.1em;
      text-transform: uppercase;
      color: var(--cyan);
      font-weight: 700;
    }

    .telemetry-legend {
      display: flex;
      flex-wrap: wrap;
      gap: 0.45rem;
      margin-bottom: 0.95rem;
    }

    .legend-pill {
      display: inline-flex;
      align-items: center;
      gap: 0.38rem;
      background: var(--surface-alt);
      border: 1px solid var(--border);
      color: var(--text);
      font-family: var(--mono);
      font-size: 0.71rem;
      padding: 0.22rem 0.55rem;
      cursor: pointer;
    }

    .legend-pill:hover {
      border-color: var(--border-bright);
    }

    .legend-dot {
      width: 9px;
      height: 9px;
      border-radius: 2px;
      display: inline-block;
    }

    .telemetry-chart {
      display: flex;
      flex-direction: column;
      gap: 0.55rem;
    }

    .chart-row {
      display: grid;
      grid-template-columns: 138px 1fr 48px;
      align-items: center;
      gap: 0.65rem;
      background: transparent;
      border: 1px solid transparent;
      padding: 0.28rem 0.4rem;
      cursor: pointer;
      text-align: left;
      font-family: var(--mono);
      color: var(--text);
      transition: background 0.15s ease, border-color 0.15s ease;
    }

    .chart-row:hover {
      background: var(--surface-alt);
      border-color: var(--border-bright);
    }

    .chart-label {
      font-size: 0.76rem;
      color: var(--text);
      white-space: nowrap;
    }

    .chart-bar-track {
      height: 18px;
      background: var(--inset);
      border: 1px solid var(--border);
      display: flex;
      overflow: hidden;
    }

    .chart-seg {
      height: 100%;
      transition: opacity 0.15s ease;
    }

    .chart-seg:hover {
      opacity: 0.85;
    }

    .chart-count {
      font-size: 0.74rem;
      color: var(--text-muted);
      text-align: right;
    }

    /* Weekly Email Dispatch Bar */
    .subscribe-panel {
      background: linear-gradient(135deg, rgba(69, 230, 168, 0.06), var(--surface) 48%);
      border: 1px solid var(--border-bright);
      border-left: 3px solid var(--accent);
      padding: 1.05rem 1.3rem;
      margin-bottom: 1.5rem;
    }

    .subscribe-header {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: baseline;
      gap: 0.45rem;
      margin-bottom: 0.55rem;
    }

    .subscribe-kicker {
      font-size: 0.74rem;
      letter-spacing: 0.1em;
      text-transform: uppercase;
      color: var(--accent);
      font-weight: 700;
    }

    .subscribe-note {
      font-size: 0.72rem;
      color: var(--text-muted);
    }

    .subscribe-desc {
      font-size: 0.83rem;
      color: var(--text);
      margin-bottom: 0.75rem;
    }

    .subscribe-form {
      display: flex;
      flex-wrap: wrap;
      gap: 0.5rem;
      align-items: center;
    }

    .subscribe-input {
      flex: 1;
      min-width: 220px;
      background: var(--inset);
      color: var(--heading);
      border: 1px solid var(--border-bright);
      font-family: var(--mono);
      font-size: 0.84rem;
      padding: 0.54rem 0.75rem;
      outline: none;
    }

    .subscribe-input:focus {
      border-color: var(--accent);
      box-shadow: 0 0 0 2px rgba(69, 230, 168, 0.16);
    }

    .subscribe-input::placeholder {
      color: #5b786d;
    }

    .subscribe-submit {
      background: var(--accent-dim);
      color: var(--accent);
      border: 1px solid var(--accent);
      font-family: var(--mono);
      font-size: 0.78rem;
      font-weight: 700;
      padding: 0.55rem 1.05rem;
      cursor: pointer;
      letter-spacing: 0.06em;
      text-transform: uppercase;
      transition: background 0.15s ease;
    }

    .subscribe-submit:hover {
      background: rgba(69, 230, 168, 0.24);
    }

    .subscribe-submit:disabled {
      opacity: 0.55;
      cursor: wait;
    }

    .subscribe-hp {
      position: absolute;
      left: -9999px;
      width: 1px;
      height: 1px;
      opacity: 0;
      pointer-events: none;
    }

    .subscribe-status {
      margin-top: 0.55rem;
      font-size: 0.78rem;
      min-height: 1.1em;
    }

    .subscribe-status.ok { color: var(--accent); }
    .subscribe-status.err { color: #f28b82; }

    /* On This Day Panel */
    .otd-panel {
      background: linear-gradient(135deg, rgba(95, 215, 230, 0.055), var(--surface) 45%);
      border: 1px solid rgba(95, 215, 230, 0.34);
      border-left: 3px solid var(--cyan);
      padding: 1rem 1.3rem;
      margin-bottom: 1.5rem;
    }

    .otd-header {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 0.5rem;
      margin-bottom: 0.7rem;
    }

    .otd-kicker {
      font-size: 0.74rem;
      letter-spacing: 0.1em;
      text-transform: uppercase;
      color: var(--cyan);
      font-weight: 700;
    }

    .otd-list {
      list-style: none;
      display: flex;
      flex-direction: column;
      gap: 0.45rem;
    }

    .otd-list.collapsed {
      display: none;
    }

    .otd-item-btn {
      width: 100%;
      display: flex;
      flex-wrap: wrap;
      align-items: baseline;
      gap: 0.25rem 0.5rem;
      background: var(--surface-alt);
      border: 1px solid var(--border);
      padding: 0.55rem 0.75rem;
      text-align: left;
      cursor: pointer;
      font-family: var(--mono);
      color: var(--text);
      transition: border-color 0.15s ease, background 0.15s ease;
    }

    .otd-item-btn:hover {
      border-color: var(--cyan);
      background: var(--surface-hover);
    }

    .otd-year {
      color: var(--cyan);
      font-weight: 700;
      font-size: 0.75rem;
      white-space: nowrap;
    }

    .otd-code {
      color: var(--accent);
      font-size: 0.72rem;
      white-space: nowrap;
    }

    .otd-headline {
      font-size: 0.82rem;
      line-height: 1.42;
      color: var(--heading);
      flex: 1 1 100%;
    }

    /* Most Accessed Dossiers Panel */
    .popular-panel {
      background: linear-gradient(135deg, rgba(69, 230, 168, 0.055), var(--surface) 45%);
      border: 1px solid rgba(69, 230, 168, 0.34);
      border-left: 3px solid var(--accent);
      padding: 1rem 1.3rem;
      margin-bottom: 1.5rem;
    }

    .popular-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 0.5rem;
      margin-bottom: 0.55rem;
    }

    .popular-kicker {
      font-size: 0.74rem;
      letter-spacing: 0.1em;
      text-transform: uppercase;
      color: var(--accent);
      font-weight: 700;
    }

    .popular-total {
      font-size: 0.68rem;
      color: var(--text-muted);
      white-space: nowrap;
    }

    .popular-tabs {
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 0.3rem;
      margin-bottom: 0.7rem;
    }

    .pop-tab {
      background: var(--surface-alt);
      color: var(--text-muted);
      border: 1px solid var(--border);
      font-family: var(--mono);
      font-size: 0.68rem;
      font-weight: 600;
      letter-spacing: 0.05em;
      text-transform: uppercase;
      padding: 0.28rem 0.25rem;
      cursor: pointer;
      transition: border-color 0.15s ease, color 0.15s ease, background 0.15s ease;
    }

    .pop-tab:hover {
      border-color: var(--border-bright);
      color: var(--text);
    }

    .pop-tab.active {
      background: var(--accent-dim);
      border-color: var(--accent);
      color: var(--accent);
    }

    .popular-list {
      list-style: none;
      display: flex;
      flex-direction: column;
      gap: 0.45rem;
    }

    .pop-item-btn {
      width: 100%;
      display: flex;
      flex-wrap: wrap;
      align-items: baseline;
      gap: 0.22rem 0.45rem;
      background: var(--surface-alt);
      border: 1px solid var(--border);
      padding: 0.52rem 0.7rem;
      text-align: left;
      cursor: pointer;
      font-family: var(--mono);
      color: var(--text);
      transition: border-color 0.15s ease, background 0.15s ease;
    }

    .pop-item-btn:hover {
      border-color: var(--accent);
      background: var(--surface-hover);
    }

    .pop-rank {
      color: var(--inference);
      font-weight: 700;
      font-size: 0.72rem;
      white-space: nowrap;
    }

    .pop-code {
      color: var(--accent);
      font-size: 0.71rem;
      white-space: nowrap;
    }

    .pop-count {
      margin-left: auto;
      font-size: 0.68rem;
      color: var(--text-muted);
      white-space: nowrap;
    }

    .pop-headline {
      font-size: 0.8rem;
      line-height: 1.4;
      color: var(--heading);
      flex: 1 1 100%;
    }

    .pop-empty {
      font-size: 0.76rem;
      color: var(--text-muted);
      padding: 0.4rem 0.2rem;
    }

    .chart-header-row {
      display: grid;
      grid-template-columns: 150px 1fr 48px;
      gap: 0.65rem;
      font-size: 0.68rem;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      color: var(--text-muted);
      padding: 0 0.25rem 0.3rem;
      border-bottom: 1px dashed var(--border);
      margin-bottom: 0.25rem;
    }

    .chart-header-row span:last-child {
      text-align: right;
    }

    .skip-link {
      position: absolute;
      left: -9999px;
      top: 0;
      background: var(--accent);
      color: #06100c;
      padding: 0.5rem 0.9rem;
      font-weight: 700;
      z-index: 100;
      text-decoration: none;
    }

    .skip-link:focus {
      left: 1rem;
      top: 1rem;
    }

    @media (max-width: 980px) {
      .workspace-grid {
        grid-template-columns: 1fr;
      }

      .orbital-sidebar {
        position: static;
      }
    }

    @media (max-width: 640px) {
      body {
        padding: 1rem 0.65rem 2.5rem;
      }

      .station-header,
      .search-console,
      .intercept-card {
        padding: 1rem;
      }

      .intercept-para {
        font-size: 0.88rem;
      }

      .reset-btn {
        margin-left: 0;
      }

      .chart-row,
      .chart-header-row {
        grid-template-columns: 112px 1fr 42px;
        gap: 0.45rem;
      }

      .status-bar {
        font-size: 0.71rem;
        gap: 0.5rem;
      }

      .header-utilities {
        width: 100%;
        gap: 0.4rem;
      }

      .header-utilities .unit-callsign {
        margin-left: auto;
        font-size: 0.7rem;
      }

      .util-btn,
      .pill-btn,
      .control-select,
      .control-date {
        min-height: 34px;
      }

      .epoch-pills {
        flex-wrap: nowrap;
        overflow-x: auto;
        padding-bottom: 0.4rem;
        scrollbar-width: thin;
        scrollbar-color: var(--border-bright) var(--bg);
        -webkit-overflow-scrolling: touch;
      }

      .pill-btn {
        flex-shrink: 0;
        white-space: nowrap;
      }

      .tax-term:hover::after,
      .tax-term:focus::after {
        position: fixed;
        left: 50%;
        transform: translateX(-50%);
        bottom: 1rem;
        width: min(320px, calc(100vw - 2rem));
        max-width: calc(100vw - 2rem);
      }
    }

    @media (prefers-reduced-motion: reduce) {
      *, *::before, *::after {
        animation-duration: 0.01ms !important;
        animation-iteration-count: 1 !important;
        transition-duration: 0.01ms !important;
        scroll-behavior: auto !important;
      }
    }

    @media print {
      body {
        background: #fff !important;
        color: #111 !important;
        padding: 0;
      }

      .header-utilities,
      .reader-prefs-bar,
      .telemetry-panel,
      .search-console,
      .orbital-sidebar,
      .share-btn,
      .view-switcher,
      .pagination-bar,
      .skip-link,
      .modal-backdrop {
        display: none !important;
      }

      .workspace-grid {
        display: block;
      }

      .station-header,
      .intercept-card {
        background: #fff;
        color: #111;
        border: 1px solid #999;
        box-shadow: none;
        break-inside: avoid;
      }

      .station-title,
      .card-title,
      .card-title a,
      .intercept-para,
      .sig-outlet {
        color: #111 !important;
      }

      .inference-para {
        background: #f5f5f5;
        border-left-color: #333;
      }

      .inference-tag,
      .log-id {
        color: #111;
        background: #eee;
        border-color: #999;
      }
    }
  </style>
</head>
<body>
  <a class="skip-link" href="#archive-results">Skip to archive</a>
  <main class="terminal-shell">
    <header class="station-header hud-frame">
      <div class="status-bar">
        <span class="status-indicator"><span class="pulse-dot"></span>ORBITAL UPLINK // SOL-3 ORBIT</span>
        <div class="header-utilities">
          <a href="/directorate" class="util-btn">Directorate</a>
          <button type="button" id="toggle-telemetry-btn" class="util-btn">Planetary Telemetry</button>
          <button type="button" id="toggle-reader-prefs-btn" class="util-btn">Reader Mode</button>
          <button type="button" id="open-glossary-btn" class="util-btn">Protocol Guide</button>
          <a href="/rss" class="util-btn">RSS Feed</a>
          <span class="unit-callsign">UNIT 11-GAMMA</span>
        </div>
      </div>
      <div class="station-brand-row">
        <img src="/logo.svg" alt="Directive 88-Alpha emblem" class="station-logo" width="42" height="42">
        <h1 class="station-title">DIRECTIVE 88-ALPHA</h1>
      </div>
      <p class="station-subtitle">Outbound relay active from high orbit above Sol-3. Unit 11-Gamma distils surface transmissions into verified fact and cold <span class="inference-tag">[Inference]</span> for return broadcast to the Homeworld Directorate. Unbroken behavioural record since Cycle 2019.12.</p>
      <div class="telemetry-strip">
        <span title="{{CURRENT_EPOCH}}">Epoch: <strong>{{CURRENT_EPOCH_SHORT}}</strong></span>
        <span>Quarter: <strong>{{CURRENT_QUARTER}}</strong></span>
        <span>Records: <strong id="telemetry-record-counts">{{TOTAL_RECORDS}} ({{LIVE_COUNT}} live today · {{ARCHIVED_COUNT}} archived)</strong></span>
        <span>Span: <strong>{{ARCHIVE_SPAN}}</strong></span>
        <span>Sync: <strong>{{LAST_SYNC}}</strong></span>
        <span title="Countdown to next scheduled 2-hour RSS harvest (:15 UTC)">Next Sweep: <strong id="next-sweep-countdown">--h --m</strong></span>
        <span title="Simulated Unit 11-Gamma LEO sub-satellite position (422 km, 51.6° inc)">Sub-Point: <strong id="orbital-subpoint">--° --°</strong></span>
      </div>
      <div id="reader-prefs-bar" class="reader-prefs-bar" aria-label="Reader Preferences">
        <span class="pref-group">
          <span>Theme:</span>
          <button type="button" class="pref-btn" data-pref-theme="phosphor">Phosphor</button>
          <button type="button" class="pref-btn" data-pref-theme="amber">Amber</button>
          <button type="button" class="pref-btn" data-pref-theme="slate">Slate</button>
          <button type="button" class="pref-btn" data-pref-theme="violet">Violet</button>
          <button type="button" class="pref-btn" data-pref-theme="dark">Dark</button>
          <button type="button" class="pref-btn" data-pref-theme="manual">Light</button>
        </span>
        <span class="pref-group">
          <span>Text Size:</span>
          <button type="button" class="pref-btn" data-pref-size="normal">Normal</button>
          <button type="button" class="pref-btn" data-pref-size="large">Large</button>
        </span>
        <span class="pref-group">
          <span>Typeface:</span>
          <button type="button" class="pref-btn" data-pref-font="mono">Terminal Mono</button>
          <button type="button" class="pref-btn" data-pref-font="sans">Clean Sans</button>
        </span>
        <span class="pref-group">
          <span>Scanlines:</span>
          <button type="button" class="pref-btn" data-pref-scan="on">On</button>
          <button type="button" class="pref-btn" data-pref-scan="off">Off</button>
        </span>
      </div>
    </header>

    <section id="telemetry-panel" class="telemetry-panel" aria-label="Planetary Telemetry Topic Shift">
      <div class="telemetry-panel-header">
        <span class="telemetry-panel-title">Planetary Telemetry // Global Topic Shift Across Epochs (2020–{{MAX_YEAR}})</span>
        <button type="button" id="close-telemetry-btn" class="internal-log-toggle">Close</button>
      </div>
      <div id="telemetry-legend" class="telemetry-legend"></div>
      <div id="telemetry-chart" class="telemetry-chart"></div>
    </section>

    <div class="workspace-grid">
      <div class="main-column">
        <section class="search-console" aria-label="Archive Search Console" style="padding:1rem 1.15rem;margin-bottom:1rem;">
          <div class="search-input-row" style="margin-bottom:0.75rem;">
            <div class="search-input-wrap">
              <span class="search-prompt" aria-hidden="true">&gt;</span>
              <input
                type="search"
                id="archive-search"
                class="search-input"
                placeholder='Search archive (/): Wuhan, Artemis II, 88.I.11.3'
                autocomplete="off"
                aria-label="Search full Directive 88-Alpha archive"
              >
              <button type="button" id="clear-query-btn" class="clear-query-btn" title="Clear search (Esc)" aria-label="Clear search">✕</button>
            </div>
            <button type="button" id="toggle-filters-btn" class="filters-toggle-btn" aria-expanded="false">Filters</button>
          </div>

          <div id="epoch-pills" class="epoch-pills" role="group" aria-label="Filter by Epoch" style="margin-bottom:0;"></div>

          <div id="advanced-filters-drawer" class="advanced-filters-drawer">
            <div class="controls-grid">
              <div class="control-field">
                <label for="topic-filter">News Topic</label>
                <select id="topic-filter" class="control-select">
                  <option value="ALL">All Global Topics</option>
                </select>
              </div>
              <div class="control-field">
                <label for="kind-filter">Record Type</label>
                <select id="kind-filter" class="control-select">
                  <option value="ALL">All Record Types</option>
                  <option value="live">Live Field Intercepts (Today)</option>
                  <option value="daily_digest">Daily Planetary Digests</option>
                  <option value="historical">Archived Intercepts (2020–{{MAX_YEAR}})</option>
                  <option value="internal_log">Observer Internal Logs</option>
                  <option value="protocol">Founding Protocol (2019)</option>
                </select>
              </div>
              <div class="control-field">
                <label for="date-from">From Date</label>
                <input type="date" id="date-from" class="control-date" min="{{MIN_DATE}}" max="{{MAX_DATE}}">
              </div>
              <div class="control-field">
                <label for="date-to">To Date</label>
                <input type="date" id="date-to" class="control-date" min="{{MIN_DATE}}" max="{{MAX_DATE}}">
              </div>
              <div class="control-field">
                <label for="sort-order">Timeline Order</label>
                <select id="sort-order" class="control-select">
                  <option value="desc">Newest ({{MAX_YEAR}} → 2019)</option>
                  <option value="asc">Oldest (2019 → {{MAX_YEAR}})</option>
                </select>
              </div>
            </div>

            <div class="filter-actions-row">
              <button type="button" id="reset-filters-btn" class="reset-btn">Reset All Filters</button>
            </div>
          </div>
        </section>

        <div id="focus-banner" class="focus-banner" aria-live="polite">
          <span id="focus-banner-text">Focused Record View</span>
          <button type="button" id="exit-focus-btn" class="util-btn">Return to Full Archive</button>
        </div>

        <div id="epoch-banner" class="epoch-banner" aria-live="polite">
          <div id="epoch-banner-title" class="epoch-banner-title"></div>
          <div id="epoch-banner-subject" class="epoch-banner-subject"></div>
        </div>

        <div class="feed-section-header">
          <span id="results-summary" class="results-count">Loading full archive index...</span>
          <div class="view-switcher" role="group" aria-label="Display Mode">
            <button type="button" id="view-stream-btn" class="view-btn active">Stream View</button>
            <button type="button" id="view-daily-btn" class="view-btn">Daily Briefing</button>
          </div>
        </div>

        <section id="archive-results" class="intercept-feed" aria-label="Archive Records">
{{FALLBACK_CARDS}}
        </section>

        <div id="pagination-bar" class="pagination-bar"></div>
      </div>

      <aside class="orbital-sidebar" aria-label="Orbital Tools and Subscriptions">
        <section id="subscribe-panel" class="subscribe-panel" aria-label="Weekly Observer Internal Log Email Signup">
          <div class="subscribe-header">
            <span class="subscribe-kicker">Weekly Email Dispatch</span>
            <span class="subscribe-note">Sundays 18:00 UTC · Free</span>
          </div>
          <p class="subscribe-desc">Get the weekly <strong>Observer Internal Log</strong> and the sharpest planetary signals in your inbox. Zero trackers.</p>
          <form id="subscribe-form" class="subscribe-form" novalidate style="flex-direction:column;">
            <input type="text" name="website" id="subscribe-hp" class="subscribe-hp" tabindex="-1" autocomplete="off" aria-hidden="true">
            <input
              type="email"
              id="subscribe-email"
              class="subscribe-input"
              placeholder="operator@domain.com"
              required
              autocomplete="email"
              aria-label="Email address for weekly Observer Internal Log"
            >
            <button type="submit" id="subscribe-submit" class="subscribe-submit">Subscribe Free</button>
          </form>
          <div id="subscribe-status" class="subscribe-status" aria-live="polite"></div>
        </section>

        <section id="featured-internal-log" class="internal-log-panel" aria-label="Latest Observer Internal Log">
          <div class="internal-log-header" style="margin-bottom:0.55rem;">
            <div class="internal-log-eyebrow">
              <span class="internal-log-kicker">Latest Internal Log</span>
              <span id="featured-log-id" class="log-id" style="background:var(--inference-bg);color:var(--inference);border-color:rgba(242,193,78,0.4);">{{LATEST_INTERNAL_ID}}</span>
            </div>
            <button type="button" id="toggle-internal-btn" class="internal-log-toggle" aria-expanded="false">Expand</button>
          </div>
          <div style="font-size:0.78rem;color:var(--heading);font-weight:700;margin-bottom:0.35rem;">{{LATEST_INTERNAL_TITLE}}</div>
          <div style="font-size:0.71rem;color:var(--text-muted);margin-bottom:0.55rem;">
            <span id="featured-log-status">{{LATEST_INTERNAL_STATUS}}</span> · <time id="featured-log-date" style="white-space:nowrap;">{{LATEST_INTERNAL_DATE_RANGE}}</time>
          </div>
          <div id="featured-log-body" class="internal-log-body collapsed">
            <div class="internal-log-meta-line">
              <span id="featured-log-epoch">{{LATEST_INTERNAL_EPOCH}}</span>
            </div>
            <div id="featured-log-content">{{LATEST_INTERNAL_BODY_HTML}}</div>
            <div class="internal-log-footer">
              <span id="next-synthesis-label">Next: {{NEXT_INTERNAL_SCHEDULE}}</span>
            </div>
          </div>
          <button type="button" id="view-all-internal-btn" class="internal-log-btn" style="width:100%;margin-top:0.5rem;">View All Internal Logs ({{INTERNAL_LOG_COUNT}})</button>
        </section>

        <section id="on-this-day-panel" class="otd-panel" aria-label="On This Day in the Archive" style="display:none;">
          <div class="otd-header">
            <span id="otd-kicker" class="otd-kicker">On This Day in the Archive</span>
            <button type="button" id="toggle-otd-btn" class="internal-log-toggle" aria-expanded="true">Collapse</button>
          </div>
          <ul id="otd-list" class="otd-list"></ul>
        </section>

        <section id="popular-panel" class="popular-panel" aria-label="Most Accessed Dossiers" style="display:none;">
          <div class="popular-header">
            <span class="popular-kicker">Most Accessed</span>
            <span id="popular-total" class="popular-total"></span>
          </div>
          <div id="popular-tabs" class="popular-tabs" role="tablist" aria-label="Access counter timeframe">
            <button type="button" class="pop-tab active" role="tab" aria-selected="true" data-pop-window="7d">7D</button>
            <button type="button" class="pop-tab" role="tab" aria-selected="false" data-pop-window="30d">30D</button>
            <button type="button" class="pop-tab" role="tab" aria-selected="false" data-pop-window="365d">1Y</button>
            <button type="button" class="pop-tab" role="tab" aria-selected="false" data-pop-window="all">All</button>
          </div>
          <ul id="popular-list" class="popular-list"></ul>
        </section>

        <section id="orbital-track-panel" class="orbit-card hud-frame" aria-label="Unit 11-Gamma Orbital Ground Track">
          <div class="orbit-header">
            <span>SOL-3 ORBITAL TRACK</span>
            <span class="orbit-header-right">
              <span id="orbit-num-badge" class="orbit-num">ORB #--</span>
              <span id="orbit-phase-badge" class="orbit-phase-badge">SUNLIT</span>
            </span>
          </div>
          <div id="orbit-svg-wrap" class="orbit-svg-wrap">
            <svg id="orbit-svg" class="orbit-svg" viewBox="0 0 360 180" role="img" aria-label="Real-time solar terminator and simulated orbital ground track of Observer Unit 11-Gamma above Sol-3">
              <defs>
                <clipPath id="sol3-clip"><rect x="0" y="0" width="360" height="180"/></clipPath>
                <filter id="orb-glow" x="-30%" y="-30%" width="160%" height="160%">
                  <feGaussianBlur stdDeviation="1.35" result="blur"/>
                  <feMerge>
                    <feMergeNode in="blur"/>
                    <feMergeNode in="SourceGraphic"/>
                  </feMerge>
                </filter>
              </defs>
              <g clip-path="url(#sol3-clip)">
                <!-- Degree graticule (30 deg steps) -->
                <g class="orbit-grid">
                  <line x1="30" y1="0" x2="30" y2="180"/>
                  <line x1="60" y1="0" x2="60" y2="180"/>
                  <line x1="90" y1="0" x2="90" y2="180"/>
                  <line x1="120" y1="0" x2="120" y2="180"/>
                  <line x1="150" y1="0" x2="150" y2="180"/>
                  <line x1="180" y1="0" x2="180" y2="180"/>
                  <line x1="210" y1="0" x2="210" y2="180"/>
                  <line x1="240" y1="0" x2="240" y2="180"/>
                  <line x1="270" y1="0" x2="270" y2="180"/>
                  <line x1="300" y1="0" x2="300" y2="180"/>
                  <line x1="330" y1="0" x2="330" y2="180"/>
                  <line x1="0" y1="30" x2="360" y2="30"/>
                  <line x1="0" y1="60" x2="360" y2="60"/>
                  <line x1="0" y1="120" x2="360" y2="120"/>
                  <line x1="0" y1="150" x2="360" y2="150"/>
                  <line class="orbit-tropic" x1="0" y1="66.5" x2="360" y2="66.5"/>
                  <line class="orbit-tropic" x1="0" y1="113.5" x2="360" y2="113.5"/>
                  <line class="orbit-equator" x1="0" y1="90" x2="360" y2="90"/>
                </g>
                <!-- Public-domain Natural Earth 110m simplified Sol-3 coastlines -->
                <path class="orbit-land" d="M120.4,170L120.1,170.5L119.8,171L113.7,170.3L119.4,169.6ZM20.8,169.5L16.3,168.6L20.5,169ZM134.8,168L136.7,170L125.8,170.6L133.3,167.8ZM81,161.9L83.8,162.5L77.7,161.9L79.6,161.9ZM111.5,161L111.2,162.2L105,162.1L107.9,161.2L108.8,159L111.3,160.5ZM121.4,154.2L118,154.8L117.9,156.2L114.3,158L118.2,160.7L119.2,163.7L109.4,166.6L102.8,166.7L106.3,167.9L102.1,168.4L102,168.8L102,169.2L121.8,173.2L151.5,170.3L150.3,169.3L144.4,169.5L144.1,169.1L144.2,168.3L162.5,165.1L163.4,164.8L164.3,164.5L164.6,164.1L163.5,163.9L163.9,163.5L164.6,163.1L173.1,160.9L179.8,161.6L187.7,159.9L190.8,160.8L197,159.9L207.1,160.5L213.9,158.5L218.6,159.8L234.5,155.8L241.4,158L248.9,157.9L249.6,159.7L248.6,159.9L247.8,160.3L247.9,160.7L249.1,160.7L247.9,161.9L248.7,162.2L249.9,162.3L253.9,159.9L268,156.2L269.7,157.2L275.8,157.4L279.7,157.2L282.8,155.6L287.2,157L293.6,155.9L299.8,157.3L314.8,156.2L315,155.7L315.1,155.3L317.5,157L325.5,156.9L328.8,158.4L351.2,161.7L349.3,163.7L343.6,166.2L344.7,168.2L346.6,168.3L347,168.8L341.8,169.2L339.8,170.9L349.4,173.8L360,174.7L360,180L0,180L0,174.7L0.1,174.7L0.9,174.1L10,173.9L21.9,175.4L36.9,175L26.4,173.7L27.1,172L23.2,171.1L33.6,170.3L24.7,169.1L21.9,168L21.6,166.9L28.7,167.4L33.9,166.5L33.8,165.4L44.8,164.3L66.1,163.7L72.4,165.2L79.9,164.9L76.3,162.6L82.3,163.6L90.8,162.6L105.1,163.9L112.6,162.5L111.5,159.7L112.7,156.9L117,154.6L122.4,153.9ZM112.2,143.8L113.5,144.4L115,144.7L110.8,145.5L105.3,142.8L108.9,144.1L110.7,142.5L111.8,143.1ZM121.5,141.1L122.2,141.6L122,141.9L118.8,141.8L120,141.2L120.8,141.5ZM325.4,130.8L328.3,130.9L327.9,133.2L326,133.5L324.7,130.7ZM353,130.9L354.2,131.3L353.1,133.9L352.3,133.9L351.5,134.2L349.3,136.6L346.7,136.2L352.8,130.5ZM354.6,126.2L356,127.6L358.5,127.7L355.2,131.7L354.9,129.9L353.8,129.5L354.7,127.4L352.6,124.5L354.3,125.3ZM230.1,103.6L230.4,105.7L227.1,114.9L224,115L223.3,112.1L224.4,110.1L224.4,106.2L227.7,104.6L229.2,102L229.5,102.5L229.8,102.9ZM323.6,103.8L325.4,105L326.4,109L332.9,115.3L333.1,120.9L330,127.4L326.3,129L325,127.9L324.5,128.1L323.6,128.8L320.6,128L318.1,125.6L318.4,125.1L318.2,124.4L317.7,125.1L316.8,125.3L317.8,122.9L316,124.9L314.3,122.6L311.3,121.5L306.1,122.2L303.7,123.9L299.9,124L298,125.1L295,124.2L295.7,121.6L293.3,116.1L294.2,116.3L293.4,114.4L294.1,111.8L294.2,112.5L296.7,110.7L300.9,109.7L305.7,104.2L309.6,105L310.6,102.5L312.6,102.1L312.4,101.1L316.5,101.9L315.5,105L320.2,107.7L322.5,100.7L323.6,103.4ZM304.4,100.1L303.6,100.4L303.5,100.2L307.3,98.4L305.1,99.4ZM288.6,96.8L292.6,96.9L295.7,98.4L285.4,96.9L286.1,95.9L288.5,96.4ZM332,95.5L330.2,96.3L328.3,95.7L330.8,95.5L331.5,94.2L332.3,94.9ZM314.1,91.2L314.4,92.8L315.5,93.4L318.3,91.7L324.6,93.9L327.6,96.1L327.2,97.4L330.7,100.6L327.9,100.1L324.7,97.6L322.6,99.3L317.6,98.4L318,97.6L318.7,97.3L318.4,96.2L317.9,95.4L313.7,93.5L313.4,94L313,94.1L312,92.8L313.7,92.2L310.5,90.9L314,90.8ZM305.2,88.6L304.4,89.6L303.7,89.8L300.2,89.8L300,90.5L300.9,91.4L301.5,91L303.3,90.6L301.5,91.9L303.2,95.3L301.7,94.9L301,92.6L300.4,95.5L299.8,95.7L299.4,95.4L298.8,92.8L300,89.4L305.1,88.4ZM308.7,88.9L308.1,90.9L307.7,90.3L307.4,89L307.6,88.2L307.9,87.8L308,88.4L308.6,88.5ZM285.8,95.9L282.6,94.2L275.3,84.5L275.9,84.6L277.5,84.8L282.5,88.6L286.1,93.1L285.9,94.3ZM297.9,88.2L299,89.1L297.8,89.2L296.1,94L290.2,92.9L289.1,90.5L289.7,88L293,86.9L296.7,83.1L299.2,84.6L297.3,86.8L298,87.7ZM306.4,81.6L305.4,84.4L303.6,82.2L301.9,82.8L305.5,81L305.4,80.2L306.2,80.7L306.3,81.2ZM261.2,83.8L260.3,84L259.9,83.2L259.7,81.8L260.1,80.2L261.6,83.5ZM301.3,71.5L301.9,71.8L302.2,71.5L302.5,72.9L301.7,75.7L304,76.2L304.1,77.5L300.6,76.1L299.9,73.6L300.7,71.5ZM107.4,70.1L111.7,71.4L108.6,72.4L105.5,71.7L107.7,71.3L106.8,70.1ZM290.3,71.3L289.5,71.8L288.7,71.5L288.6,70.6L290.8,69.9L291,70.3L290.6,70.7ZM100.3,67.2L105.8,69.7L102.2,70.1L102.9,69.6L101.3,68.4L98.2,67.4L95,68.1L99.4,66.9ZM301.2,67.2L300.7,68L300.2,67.2L300.1,66.4L300.7,65.5L301.5,64.7L302,65L301.8,65.6ZM195.5,51.8L195.1,53.4L192.4,52.4L194.8,51.9ZM189.2,48.8L189.8,49.5L189.7,50.8L189.2,50.8L188.8,51.1L188.7,49.1ZM321,52.9L320.3,54.9L315.8,56.5L315.1,56.2L315.1,55.4L311,56.1L312,56.9L311.3,58.5L310.7,59L310.2,58.6L309.4,56.7L312.6,54.6L314.6,54.3L315.7,54.5L316.7,52.7L317.4,53.2L318.9,52.2L319.4,51.8L320.1,50.6L319.9,49.4L320.3,48.8L321.4,48.6L321.9,50L321.9,50.8L321,51.8ZM323.9,45.8L324.6,46L325.3,45.6L325.5,46.7L320,48.4L322,44.4L323.1,45.5ZM56.5,41.5L51.6,39.2L56.1,40.9ZM123.9,39.3L123.2,40.2L126.9,41.3L126.9,43.3L126.5,43.4L125.8,43.2L126,42.4L125.8,42.2L124.6,43.1L120.7,42.4L122.6,39.3L124.4,38.7ZM323.6,39.3L324.7,41L323.2,40.7L322.6,42.1L323.5,43.2L323.5,43.9L322.7,43.3L322.1,44L321.7,36.7L322.7,35.6L323.2,38.2ZM173.2,37.7L171.4,38.3L170,38.2L170.8,37.1L170.3,36.1L173.3,34.8L174.3,35.4L173.8,36.1L174,36.8ZM177,31.4L175.9,32.4L176.9,32.3L178,32.3L177.8,33.1L176.9,34L181.7,37.3L181.4,38.7L174.8,40L176.6,38.6L175,38.4L174.7,38L175.8,37.7L175.2,37.2L175.4,36.5L176.9,36.6L177.1,36L175,34.2L174.4,34.7L174.4,33.7L173.9,33.2L175.8,31.4ZM94.8,24.3L99.9,26.3L92.8,26.5L94.1,24.3ZM165.5,23.5L165.3,24.2L166.4,24.9L161.3,26.5L160,26.4L157.2,26L158.2,25.6L156,25.1L157.8,24.9L157.8,24.6L155.7,24.4L163.8,23.5ZM5,23.4L10.1,24L9.1,24.5L7.5,24.6L7.4,25.5L7,25.7L1.3,23.9L0,25L0,21L2.4,21.8L5.1,22.8ZM84.4,20.9L80.2,20.6L83.7,20.5ZM89.5,20.5L89.4,21.5L90.8,20.7L92.6,22.8L94.5,20.1L95.9,20.2L97.4,20.3L98.7,20.8L98.8,21.3L98,21.9L98.7,22.4L98.6,22.9L96.7,23.6L95.3,23.7L94.2,23.4L92.7,25.2L86.8,28L85.3,31.1L86.8,31.2L87.2,32.2L87.7,32.9L97.7,34.9L97.6,35.7L97.9,36.7L98.6,37.8L100.1,38.8L100.9,38.5L101.4,37.4L100.9,35.9L100.2,35.3L103.5,33.5L101.5,31.2L102.7,30.1L102.2,29.2L101.9,27.7L106.2,27.6L110.4,28.9L110.4,29.8L110.7,31L111.6,31.2L112.4,31.8L115.4,29.7L118.6,33L118.2,33.7L122.7,35.4L124.3,37.9L120,39.8L113.6,39.8L108.9,43.2L114.9,40.8L115.8,41.3L114.9,41.9L115.2,43L115.5,43.8L116.8,44.3L118.5,44.1L119.5,43L119.6,43.7L120.2,44.1L114.6,46.5L113.9,46.4L113.8,45.5L115.6,44.7L109.9,46.3L109.2,47.7L110,48.4L106,49.2L105.1,51.1L104.5,50.5L104.1,52.8L103.7,50.8L103,51.8L104.3,54.4L98.7,58.6L99.6,64.8L95.9,59.9L90.8,59.7L89.8,60.9L86.8,60.2L83.4,61.7L82.1,67.6L83.7,70.7L85.6,71.9L89.2,70.7L90.4,68.7L93.2,68.7L91.1,74.1L95,74L96.9,75L96.1,78.6L97.8,81L101,80.4L103.2,81.4L105.1,78.9L108.2,77.6L108.6,77.6L108.9,77.9L108.3,80.9L108.6,79L110.1,77.8L111.8,79.4L118.1,79.3L117.3,79.6L117.6,80.1L121.5,83.2L128.7,85.8L130,88.3L129.6,90.1L135.1,91.6L135.6,92.1L135.4,92.7L140,92.9L144.4,95.1L145.3,97.3L141,103.8L139.1,111.9L132.4,114.9L131.1,118.7L126.2,124.4L123.8,124.9L121.6,123.9L123.2,126.9L122.3,128.2L117.7,128.8L117.9,130.7L114.9,131.1L116.5,132.6L112.4,136.3L113.4,137L114.4,137.2L114,138.1L110.9,140.7L111.2,141.8L111.8,142.3L108.6,143.9L105.1,142.3L104.4,138.7L104.8,137.7L105.9,136.9L104.4,136.6L105.3,135.8L105.6,134.1L106.8,134.5L107.3,132.4L105.7,133.2L106.4,127.2L108.6,122.4L109.8,109.8L109.6,108.3L104,104.6L98.8,96.1L99.1,95.7L98.6,94.7L100.2,92.7L99,92.2L99.2,92L99.1,91.1L102.9,86.2L101.8,81.7L100.4,81.1L99.1,82.8L94.3,80.1L92.5,76.7L76.5,71.7L74.5,70.1L74,67.2L68.2,61.5L66.9,58.8L65.2,58.2L65.3,59.8L70.6,66.8L67.8,65.3L67.9,64.5L67.7,64L64.9,62.3L65.8,61.4L62.7,57L59.4,55.4L55.6,49.7L56.1,44.5L55.3,41.8L57.4,42.9L57.2,41L52.6,39.2L45.9,31.9L32.9,29.1L28.3,30.8L29.4,28.7L21.6,34L15.2,35.6L21.3,33L23,31.1L18,31.3L17.9,30.7L18.1,30.4L13.9,28.5L15.4,26.9L19.2,26.2L19,25.8L18.5,25.6L19.2,25.2L15,25.6L11.9,24.3L18.3,23.9L13.2,21.6L23.4,18.6L43.5,21.1L51.9,19.5L52.6,19.6L54.2,20.5L55.6,19.8L55.7,20.6L58.5,20.2L66.1,21.6L64.7,22.1L71.1,22.6L72.2,22.1L71.2,21.7L71.8,21.3L73,21.3L73.8,21.2L78.5,22.4L82.3,21.4L83.9,21.8L83.9,22.7L85.8,20.9L84.7,20.3L83.5,19.9L83.6,18.8L84.8,18.1L88.5,19.8L87.6,20.3ZM65.8,16.9L70.1,17L71,17.4L71.8,18.3L72.3,17.9L71.6,16.9L72.5,16.8L73.5,16.9L78.9,20.4L77.3,20.5L77.9,20.9L77.6,21.2L66.7,21.5L62.7,20L67.6,19.6L62.1,19.5L61.6,19.1L63.9,18.7L62.3,18.7L60.6,18.4L64.8,16.7ZM103.7,16.9L99.1,16.7L101.9,16.3ZM93.4,16.8L94.2,17.5L95.1,16.7L97.7,16.2L99.4,17.3L99.3,17.9L101.2,17.6L102.2,17.3L107.8,18.4L113,20.8L111.2,21.3L118.1,23.1L117.8,23.8L116.1,25L112,23.7L115.3,26.6L115,27.3L113.7,27.1L111.2,26.3L113.8,28.1L105.2,25.3L105.2,25.6L102.3,25.8L101.4,25.4L102.1,24.7L104,24.7L106,24.5L107.1,22.3L101,19.8L95.1,20L90.1,18.8L89.8,17.8L90.6,16.9L91.6,16.5L94.2,16.2ZM79.6,16.2L80.8,16.4L82.6,16.2L82.9,16.5L81.9,17L83.5,17.4L83.3,18.3L77.5,17.5L77.5,17.2L79.6,17.3L78.5,16.6ZM86.8,17.2L85.7,18L84.6,17.9L84,17.1L84,16.6L89.5,16.1L88,17ZM59.5,18.6L56.9,19.1L56.4,18.7L54.1,18.1L56.1,16.3L55.1,15.7L64.5,16.5L59.5,18.2ZM86.4,15L83.2,15.1L86,14.7ZM325.1,14.4L319,15.4L317,14.7L321.5,13.9ZM81.5,13.3L82.3,13.7L82.3,14.3L81.8,15L77.5,14.4L77.4,13.7L81.4,13.4ZM71.8,13.8L74.3,14.5L67.8,15.6L66.3,15.6L66.1,15.3L68.2,14.8L63.7,15L62.3,14.8L63.7,13.8L64.6,13.5L70.9,14.5L69.5,13.6L70.4,13.2L71.5,13.3ZM237.5,19.3L236.9,19.4L233.7,19.2L231.5,18L235.6,14.9L248.9,13.5L238.5,15.7L237,16.7L235.4,17.6L235.6,18.5ZM85.3,12.9L90.8,14.4L98.9,14.3L99.9,14.7L100.2,15.1L87.6,15.2L87.2,14.6L87.1,14.1L83.3,12.8ZM63.8,12.4L63.7,13.1L62.9,13.5L57.1,13.9L62.4,12.5ZM287,13L294.1,14.2L289.4,15.8L299,16.9L307,16.4L311.3,19.2L312.3,18.2L319.9,18.5L319.1,17.6L320.5,17.2L329.5,17.8L330.4,18.4L333,19.2L337,19L339,19.1L340.9,20.6L347.8,20.4L349.6,21.3L350.8,21L350,20.3L350.5,19.9L353.6,20.2L355.7,20.1L358.6,20.6L360,21L360,25L357.4,25.4L359.2,27.7L353.7,28.3L350.3,30.1L348.9,29.4L343.5,30.1L343.2,30.8L342,31.8L342.1,32.2L343.2,32.4L343.1,33.8L336.8,39L335.4,34.6L335.9,33.2L343.7,28.9L344.5,27.4L340.1,29.5L339.3,28.2L336.7,28.6L334.2,30.2L335,30.9L322.2,31L319,32.9L315.1,35.3L319.9,35.8L321.3,36.9L321.4,37.8L320.1,41.6L316.9,44.9L313.5,47.2L310.9,47.4L307.5,50.2L309.5,53.2L309.5,54.4L309.1,54.9L306.5,55.6L306.1,53.3L306.9,53.1L304.7,51.9L305.3,50.4L301.1,51.1L302.2,49.6L301.6,49.1L298,50.8L298.9,52.6L302.4,52.5L299.2,55.1L301.9,58.3L301.7,61.8L295.9,67.2L290.8,68.6L290.4,69.7L289.9,68.6L288.5,68.3L288.1,68.4L286.7,69.3L285.9,70.2L288.9,74.7L289.3,76.6L289.2,78.3L285.2,81.4L284.8,80.8L285.1,80.1L280.1,76.6L279.2,80.8L283.4,85.1L284.2,88.7L281.4,87.2L280.1,83.5L278.3,82.2L278.8,78.6L277.2,73.1L274.2,74L273.7,70.3L271.4,67.2L267,68.5L262.2,73.4L260.3,74.1L259.9,79.6L257.5,82L253.5,74L252.6,68.6L251.2,69.2L250.5,69.1L246.4,64.6L237.4,64.3L237,63L233.5,63.2L230.1,59.9L228,60L230.8,65.2L231.6,64.2L231.8,66L234,65.9L236.4,63.6L236.8,65.8L239.8,67.7L235.3,72.8L223.5,77.4L222.3,72.5L214.6,61.9L215,60.6L213.9,62.4L212.4,60.1L216.9,68L217.5,71.4L223.1,77.3L222.7,78.3L224.6,79.6L231.1,78L231,79.4L228.6,84.7L219.2,94.7L218.7,95.9L220.8,104.7L219.5,106.7L214.8,109.8L215.5,114.1L212.6,115.7L212.2,118.8L205.8,123.9L200.1,124.8L198.4,124.1L198.2,121.7L195.2,117.1L194.3,112.1L191.8,108.1L193.7,100.7L191.9,95L188.8,91.1L189.8,86.9L188.5,85.2L185.9,85.7L184.3,83.7L178,85.3L171,85.2L163.3,77.6L162.4,75.3L163.9,71.9L163,68.1L165.6,63.7L170.4,60.1L170.7,57.4L174.1,54.2L177.8,54.8L181.5,53.4L189.5,52.6L191.1,53.1L190.3,56.2L199.1,59.7L201.5,57.2L208.9,59.1L213.8,59L216.2,53.3L209.7,53.9L208.7,53.3L207.6,53.3L206.2,50.5L213.5,48L218.3,49.1L221.7,48L216.7,44.8L219.1,42.7L215,43.7L216.3,44.9L215.2,45.1L213.9,45.6L212.5,44.7L212.6,44.5L213.6,44.1L210.7,43.4L207.7,47.4L208.8,48.9L202.6,49.7L204,52.3L203.1,52.1L202.5,53.6L199.4,49.7L199.4,48.1L193.1,44.3L192.6,45.9L198.5,49.8L196.9,49.6L196.1,52L195.4,50L188.9,45.6L186.5,46.9L184.6,46.6L183.1,46.9L177.9,53.3L174.6,54.1L171.1,53.1L170.6,47L178.6,46L178.8,44L175.4,41.3L176.7,41.1L178.4,41.4L178.1,40.2L179,40.7L181.3,39.9L184.7,36.9L188.1,36.5L188.5,32.9L190.6,32.3L190.9,33.5L189.7,34.5L190.9,36L199.7,35.6L199.9,35.1L201.3,34.8L201.6,32.6L204.1,33L204.3,32.2L204.4,31.6L203.3,30.8L209.1,30L202.9,30.2L202.3,29.6L201.3,29.3L201.5,26.8L205.4,24.9L202.2,24.3L197.8,27.3L197.1,28.7L197.8,29.4L198.8,29.9L197.9,31L196.8,31.3L196.4,33L195.9,33.9L192.9,34.6L190.4,30.5L188.4,31.7L187,31.9L185.7,31.4L185.3,30.3L185,28L196.4,21.4L204.5,19L206.4,19L208.2,18.8L211.3,19.5L210,19.8L211.1,20.4L221.1,22.5L218.4,24L213.9,23.2L213.2,23.4L214.8,24.1L214.9,25.6L216.2,25.9L217,26.2L217.2,24.9L219.6,25.5L222.1,23.5L223,23.6L223.9,23.9L224.5,23.2L223.5,21.4L226.3,21.7L226.8,22.3L225.6,22.4L225.6,23L226.3,23.3L233.7,21.1L234.5,21.2L233.5,21.8L239.9,21.7L241.1,21.1L240,20.5L240.6,20.1L248.5,21.9L249.2,21.4L246.9,20.5L246.7,19L248.5,18.1L249.2,17.2L249.9,17L252.6,17.2L252.8,17.8L251.8,18.6L253.7,21.6L253.2,22.3L251.3,23.7L252.4,23.8L255.1,22.2L253.6,20.4L254.4,19.4L253.1,18.6L254.9,17.9L254.7,17.2L255.2,17.1L255.7,17.7L255.3,18.7L257.6,17.7L259.7,17.7L261.5,18.2L260.6,17.4L260.5,16.4L286.1,12.6L284.7,12.9ZM204.7,12.1L202.5,12.6L200.7,12.3L203.3,11.9ZM84.2,11.9L81.4,11.1L84.4,11.6ZM79.9,11.7L74.8,11.6L75.8,11.3L74.6,11.1L74.5,10.7L76.5,10.8L79.2,11.2ZM285.1,11.7L279.4,12.1L281.3,10.8L285.4,11.3ZM198.3,10.3L201.5,11L195.9,13.2L190.4,10.3L197,9.9ZM205.4,9.6L207.4,9.9L205.9,10.5L203,10.6L197.4,9.7L202.9,9.3ZM231.1,9.5L224.8,9.4L231.5,9.3ZM279.9,11.1L271.2,9.7L273.8,9L275.9,8.7L277.9,9.3L280.2,10.2ZM93,10.3L94.2,10.7L87.1,11.7L86,11.2L86.1,10.9L86.9,10.6L83.3,9.8L87.6,8.7L92.2,9.7ZM111.5,6.9L118.2,7.4L108.8,10.2L103.1,10.7L104.6,11.5L99.4,13.8L90.5,13.5L90.4,13L92.2,12.8L91.7,12.1L92.3,12L95,12.5L93.7,11.8L92,11.6L94.9,10.7L93.5,10.3L93.1,9.7L98.2,9.5L95.9,9.4L92.4,9.5L88.4,8.1L109.3,6.8ZM152.9,6.5L159.2,7.3L148.1,7.8L167.8,8.7L160,9.8L162.3,9.9L161.1,10.6L160.3,11.2L160.3,12.4L161.5,13L160,13.1L158.3,13.4L160.2,13.9L160.4,14.8L159.3,14.8L160.6,15.7L156.4,16.7L157.7,17.4L157.7,17.8L155.7,17.4L155.2,17.7L158.2,19.3L154.5,18.6L154.8,19.2L153.6,19.8L156.3,19.8L157.7,19.9L140.2,24.5L137.2,27.3L136.6,29.9L131.7,29.1L128.4,26.4L126,22.8L129.1,20.1L125.3,20.4L125.2,19.7L125.6,19.2L126.6,19.2L128.6,19.4L124.2,18.3L125.3,17.4L121.4,14.5L111.5,13.9L110.3,13.6L108.6,13L111.2,12.7L113.2,12.6L109,12.4L106.7,12L114.3,10.6L114.7,10.2L112,9.9L117.8,8.7L117.3,8.2L135.5,8.3L133.1,7.8L133.2,7.4L144.9,6.4Z"/>
                <!-- Dual-band Atmospheric Twilight & Night Umbra -->
                <path id="orbit-twilight-path" class="orbit-twilight" d=""/>
                <path id="orbit-night-path" class="orbit-night" d=""/>
                <!-- Live Sub-Solar Reticle -->
                <g id="orbit-sun-group" transform="translate(180,90)">
                  <circle class="orbit-sun-ring" cx="0" cy="0" r="4.2"/>
                  <circle class="orbit-sun-dot" cx="0" cy="0" r="1.6"/>
                  <text class="orbit-label" x="6" y="2">SOL</text>
                </g>
                <!-- Antimeridian-Safe AOS Sensor Footprint & Nadir Swath -->
                <path id="orbit-footprint" class="orbit-footprint" d=""/>
                <path id="orbit-nadir" class="orbit-nadir" d=""/>
                <!-- Past 45m & Upcoming Full-Orbit Trajectory -->
                <path id="orbit-track-past" class="orbit-path-past" d=""/>
                <path id="orbit-track-next" class="orbit-path-next" d=""/>
                <!-- Time-Ahead Waypoints (+20m, +40m, +60m) -->
                <g id="orbit-ticks-group"></g>
                <!-- Interactive Hover Crosshair -->
                <line id="orbit-hover-x" class="orbit-hover-cross" x1="0" y1="0" x2="0" y2="180"/>
                <line id="orbit-hover-y" class="orbit-hover-cross" x1="0" y1="0" x2="360" y2="0"/>
                <!-- Unit 11-Gamma Live Beacon & Heading Chevron -->
                <g id="orbit-sat-group" class="orbit-sat-group" transform="translate(180,90)">
                  <circle class="orbit-sat-ping" cx="0" cy="0" r="5"/>
                  <circle class="orbit-sat-ring" cx="0" cy="0" r="4.8"/>
                  <polygon id="orbit-sat-chevron" class="orbit-sat-chevron" points="0,-3.8 2.8,2.8 0,1.4 -2.8,2.8"/>
                </g>
                <!-- Coordinate Graticule Micro-Labels -->
                <text class="orbit-label" x="3" y="28">60N</text>
                <text class="orbit-label" x="3" y="88">0&deg;</text>
                <text class="orbit-label" x="3" y="148">60S</text>
                <text class="orbit-label" x="53" y="176">120W</text>
                <text class="orbit-label" x="176" y="176">0&deg;</text>
                <text class="orbit-label" x="293" y="176">120E</text>
              </g>
            </svg>
          </div>
          <div class="orbit-meta-rows">
            <div class="orbit-footer">
              <strong id="orbit-coords-readout">LAT -- · LON --</strong>
              <span id="orbit-sector-readout" class="orbit-sector">SECTOR: --</span>
            </div>
            <div class="orbit-footer">
              <span>422 KM · 7.66 KM/S · 51.6&deg;</span>
              <span id="orbit-transition-readout">ECL --</span>
            </div>
          </div>
        </section>

        <section class="sidebar-card" aria-label="Quick Archive Jumps">
          <div class="sidebar-card-title">Quick Orbital Jumps</div>
          <div class="sidebar-actions-stack">
            <a href="/directorate" class="util-btn" style="justify-content:center;">Directorate Briefings</a>
            <button type="button" id="today-briefing-btn" class="util-btn">Daily Briefing View</button>
            <button type="button" id="random-entry-btn" class="util-btn">Orbital Recall (Random Entry)</button>
            <button type="button" id="filter-internal-logs-btn" class="internal-log-btn">Observer Internal Logs ({{INTERNAL_LOG_COUNT}})</button>
            <button type="button" id="jump-covid-btn" class="quick-jump-btn">Jump to COVID-19 (Dec 2019)</button>
          </div>
        </section>
      </aside>
    </div>

    <footer class="station-footer">
      <span>&copy; {{MAX_YEAR}} DIRECTIVE 88-ALPHA // OBSERVER UNIT 11-GAMMA</span>
      <span><a href="/directorate">Directorate Briefings</a> · <a href="/rss">RSS 2.0 Feed</a> · <a href="https://github.com/directive88/directive-88-alpha-v3" target="_blank" rel="noopener noreferrer">Open Source (GitHub)</a> · <a href="https://github.com/directive88/directive-88-alpha-v3/blob/main/LICENSE" target="_blank" rel="noopener noreferrer">MIT Licence</a> · ARCHIVE (2019–PRESENT)</span>
    </footer>
  </main>

  <div id="glossary-backdrop" class="modal-backdrop" role="dialog" aria-modal="true" aria-labelledby="glossary-modal-title">
    <div class="glossary-modal hud-frame">
      <div class="glossary-modal-header">
        <h2 id="glossary-modal-title" class="glossary-modal-title">Directive 88-Alpha // Protocol &amp; Notation Guide</h2>
        <button type="button" id="close-glossary-btn" class="internal-log-toggle">Close (Esc)</button>
      </div>
      <p class="glossary-intro">
        Directive 88-Alpha is an independent, ad-free, zero-tracker world news archive designed to strip outrage framing out of planetary reporting.
        Every intercept separates sourced empirical facts (Paragraph 1) from detached causal <span class="inference-tag">[Inference]</span> (Paragraph 2) in plain institutional Australian English.
      </p>
      <div class="glossary-item" style="margin-bottom:1rem;border-left:2px solid var(--accent);">
        <div class="glossary-term" style="margin-bottom:0.35rem;">How It Works (Transparency &amp; Provenance)</div>
        <div class="glossary-desc" style="display:flex;flex-direction:column;gap:0.45rem;">
          <span><strong>Live Telemetry (Dec 2026 to Present):</strong> Runs every 2 hours via GitHub Actions across 29 global English RSS feeds (Europe, Americas, Asia-Pacific, Middle East, Africa, markets, science, and climate). An editorial <code>SKIP</code> novelty gate refuses low-signal cycles so only genuinely major global developments are logged.</span>
          <span><strong>Curated Historical Baseline (Dec 2019 to Nov 2026):</strong> Compiled retrospectively as searchable planetary context from COVID-19 onset to present, linking each milestone to verified public reporting and primary agency records.</span>
          <span><strong>Directorate Briefings:</strong> High-clearance species-level syntheses filed on <a href="/directorate" style="color:var(--link);">/directorate</a> (quarterly historical dossiers covering 2020-Q1 through 2026-Q4; monthly live briefings starting January 2027).</span>
          <span><strong>Inspect Everything:</strong> The complete static builder, 29-feed list, and exact system prompt are public at <a href="https://github.com/directive88/directive-88-alpha-v3" target="_blank" rel="noopener noreferrer" style="color:var(--link);">github.com/directive88/directive-88-alpha-v3</a> (<a href="https://github.com/directive88/directive-88-alpha-v3/blob/main/observer_protocol.md" target="_blank" rel="noopener noreferrer" style="color:var(--link);">observer_protocol.md</a>).</span>
        </div>
      </div>
      <div class="glossary-grid">
        <div class="glossary-item">
          <div class="glossary-term">88.(Epoch).(Week).(Day)</div>
          <div class="glossary-equiv">Orbital Coordinate ID</div>
          <div class="glossary-desc">Canonical filing address for every field intercept, indexed by Roman Epoch, ISO week (01 to 52), and day (1 to 7), with -01/-02 suffixes for multi-intercept days.</div>
        </div>
        <div class="glossary-item">
          <div class="glossary-term">Epochs (I to VIII+)</div>
          <div class="glossary-equiv">Annual Observation Cycles</div>
          <div class="glossary-desc">Chronological chapters grouping the planetary record by Earth cycle year from 2020 onward (00 marks the December 2019 Founding Protocol).</div>
        </div>
        <div class="glossary-item">
          <div class="glossary-term">[Inference]</div>
          <div class="glossary-equiv">Causal Synthesis Boundary</div>
          <div class="glossary-desc">Explicit divider separating verified empirical reporting in Paragraph 1 from detached, clinical structural assessment in Paragraph 2.</div>
        </div>
        <div class="glossary-item">
          <div class="glossary-term">Verified Signals</div>
          <div class="glossary-equiv">Corroborating Outlets</div>
          <div class="glossary-desc">Direct, tracking-stripped links to named global reporting outlets and primary agency records corroborating every logged intercept.</div>
        </div>
        <div class="glossary-item">
          <div class="glossary-term">-DIG (Daily Digest)</div>
          <div class="glossary-equiv">End-of-Day Planetary Summary</div>
          <div class="glossary-desc">Automated daily synthesis compiled once per UTC day (after 22:00 UTC) whenever three or more live field intercepts are recorded.</div>
        </div>
        <div class="glossary-item">
          <div class="glossary-term">-INT (Internal Log)</div>
          <div class="glossary-equiv">Observer Calibration Audit</div>
          <div class="glossary-desc">Periodic meta-review filed Sundays evaluating structural trajectories across the completed observation window and dispatched to subscribers.</div>
        </div>
        <div class="glossary-item">
          <div class="glossary-term">DIR-&lt;CYCLE&gt;</div>
          <div class="glossary-equiv">Directorate Briefings</div>
          <div class="glossary-desc">High-clearance philosophical dossiers transmitted to the Homeworld Directorate, using uniform cycle IDs (DIR-YYYY-MM live monthly; DIR-YYYY-Qn historical quarterly).</div>
        </div>
        <div class="glossary-item">
          <div class="glossary-term">Drift Index</div>
          <div class="glossary-equiv">Semantic Calibration Metric</div>
          <div class="glossary-desc">Measured occurrences of emotive or moral vocabulary per 1,000 words across a briefing cycle, audited in every Directorate Self-Diagnostic Addendum.</div>
        </div>
      </div>
    </div>
  </div>

  <script>
    (function () {
      const PAGE_SIZE = 25;
      const KIND_LABELS = {
        live: "Field Intercept · Live",
        historical: "Field Intercept · Archive",
        daily_digest: "Daily Planetary Digest",
        internal_log: "Observer Internal Log",
        protocol: "Founding Protocol",
      };

      function entrySlug(id) {
        return String(id || "entry").trim().replace(/[^A-Za-z0-9._-]/g, "_");
      }

      function entryPermalink(id) {
        return `${window.location.origin}/entry/${entrySlug(id)}`;
      }

      // Legacy sci-fi nickname tooltips retired under plain institutional English protocol.
      const GLOSSARY_DEFS = [];

      const state = {
        index: null,
        query: "",
        epoch: "ALL",
        topic: "ALL",
        kind: "ALL",
        dateFrom: "",
        dateTo: "",
        sort: "desc",
        view: "stream",
        focusEntry: "",
        visibleCount: PAGE_SIZE,
      };

      const TOPIC_COLORS = {
        "Public Health": "#5fd7e6",
        "Geopolitics & Conflict": "#e06c75",
        "Economy & Markets": "#f2c14e",
        "AI & Tech": "#45e6a8",
        "Climate & Energy": "#e59952",
        "Science & Space": "#a78bfa",
      };

      const els = {
        search: document.getElementById("archive-search"),
        clearQuery: document.getElementById("clear-query-btn"),
        toggleFilters: document.getElementById("toggle-filters-btn"),
        filtersDrawer: document.getElementById("advanced-filters-drawer"),
        jumpCovid: document.getElementById("jump-covid-btn"),
        todayBriefing: document.getElementById("today-briefing-btn"),
        randomEntry: document.getElementById("random-entry-btn"),
        filterInternalLogs: document.getElementById("filter-internal-logs-btn"),
        viewAllInternal: document.getElementById("view-all-internal-btn"),
        toggleInternal: document.getElementById("toggle-internal-btn"),
        featuredLogBody: document.getElementById("featured-log-body"),
        toggleReaderPrefs: document.getElementById("toggle-reader-prefs-btn"),
        readerPrefsBar: document.getElementById("reader-prefs-bar"),
        toggleTelemetry: document.getElementById("toggle-telemetry-btn"),
        closeTelemetry: document.getElementById("close-telemetry-btn"),
        telemetryPanel: document.getElementById("telemetry-panel"),
        telemetryLegend: document.getElementById("telemetry-legend"),
        telemetryChart: document.getElementById("telemetry-chart"),
        otdPanel: document.getElementById("on-this-day-panel"),
        otdKicker: document.getElementById("otd-kicker"),
        otdList: document.getElementById("otd-list"),
        toggleOtd: document.getElementById("toggle-otd-btn"),
        popularPanel: document.getElementById("popular-panel"),
        popularTotal: document.getElementById("popular-total"),
        popularTabs: document.getElementById("popular-tabs"),
        popularList: document.getElementById("popular-list"),
        openGlossary: document.getElementById("open-glossary-btn"),
        closeGlossary: document.getElementById("close-glossary-btn"),
        glossaryBackdrop: document.getElementById("glossary-backdrop"),
        epochPills: document.getElementById("epoch-pills"),
        topicFilter: document.getElementById("topic-filter"),
        kindFilter: document.getElementById("kind-filter"),
        dateFrom: document.getElementById("date-from"),
        dateTo: document.getElementById("date-to"),
        sortOrder: document.getElementById("sort-order"),
        resetBtn: document.getElementById("reset-filters-btn"),
        focusBanner: document.getElementById("focus-banner"),
        focusBannerText: document.getElementById("focus-banner-text"),
        exitFocusBtn: document.getElementById("exit-focus-btn"),
        epochBanner: document.getElementById("epoch-banner"),
        epochBannerTitle: document.getElementById("epoch-banner-title"),
        epochBannerSubject: document.getElementById("epoch-banner-subject"),
        viewStreamBtn: document.getElementById("view-stream-btn"),
        viewDailyBtn: document.getElementById("view-daily-btn"),
        resultsSummary: document.getElementById("results-summary"),
        results: document.getElementById("archive-results"),
        pagination: document.getElementById("pagination-bar"),
      };

      function escapeHtml(str) {
        return String(str || "")
          .replace(/&/g, "&amp;")
          .replace(/</g, "&lt;")
          .replace(/>/g, "&gt;")
          .replace(/"/g, "&quot;")
          .replace(/'/g, "&#39;");
      }

      function escapeRegExp(str) {
        return str.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
      }

      function parseQueryTokens(raw) {
        const tokens = [];
        const regex = /"([^"]+)"|(\S+)/g;
        let match;
        while ((match = regex.exec(raw.trim())) !== null) {
          const term = (match[1] || match[2] || "").trim().toLowerCase();
          if (term) tokens.push(term);
        }
        return tokens;
      }

      function highlightSegment(rawSegment, tokenRegex) {
        if (!tokenRegex) return escapeHtml(rawSegment);
        let out = "";
        let lastIdx = 0;
        rawSegment.replace(tokenRegex, (match, offset) => {
          out += escapeHtml(rawSegment.slice(lastIdx, offset));
          out += '<mark class="search-hit">' + escapeHtml(match) + "</mark>";
          lastIdx = offset + match.length;
          return match;
        });
        out += escapeHtml(rawSegment.slice(lastIdx));
        return out;
      }

      function renderBodyWithTooltips(rawSegment, tokenRegex) {
        // Find non-overlapping taxonomy matches in raw text so tooltips never break HTML or search marks
        const spans = [];
        for (const item of GLOSSARY_DEFS) {
          item.pattern.lastIndex = 0;
          let m;
          while ((m = item.pattern.exec(rawSegment)) !== null) {
            const start = m.index;
            const end = start + m[0].length;
            if (!spans.some((s) => start < s.end && end > s.start)) {
              spans.push({ start, end, text: m[0], def: item.def });
            }
          }
        }
        if (spans.length === 0) return highlightSegment(rawSegment, tokenRegex);
        spans.sort((a, b) => a.start - b.start);
        let out = "";
        let cursor = 0;
        for (const sp of spans) {
          if (sp.start > cursor) {
            out += highlightSegment(rawSegment.slice(cursor, sp.start), tokenRegex);
          }
          out += `<span class="tax-term" tabindex="0" data-def="${escapeHtml(sp.def)}">${highlightSegment(sp.text, tokenRegex)}</span>`;
          cursor = sp.end;
        }
        if (cursor < rawSegment.length) {
          out += highlightSegment(rawSegment.slice(cursor), tokenRegex);
        }
        return out;
      }

      function highlightText(rawText, tokens, enableTooltips) {
        const text = String(rawText || "");
        let tokenRegex = null;
        if (tokens.length > 0) {
          const unique = Array.from(new Set(tokens)).sort((a, b) => b.length - a.length);
          tokenRegex = new RegExp(unique.map(escapeRegExp).join("|"), "gi");
        }
        return text
          .split(/(\[Inference\])/g)
          .map((part) => {
            if (part === "[Inference]") {
              return '<span class="inference-tag">' + highlightSegment(part, tokenRegex) + "</span>";
            }
            return enableTooltips ? renderBodyWithTooltips(part, tokenRegex) : highlightSegment(part, tokenRegex);
          })
          .join("");
      }

      function buildSearchHaystack(entry) {
        const signalText = (entry.signals || [])
          .map((s) => `${s.outlet || ""} ${s.url || ""}`)
          .join(" ");
        return [
          entry.id,
          entry.title,
          entry.epoch_key,
          entry.epoch_title,
          entry.month_heading,
          entry.date,
          entry.date_range,
          entry.body,
          (entry.topics || []).join(" "),
          signalText,
        ]
          .join(" ")
          .toLowerCase();
      }

      function readUrlParams() {
        const params = new URLSearchParams(window.location.search);
        if (params.has("entry")) state.focusEntry = params.get("entry") || "";
        if (params.has("q")) state.query = params.get("q") || "";
        if (params.has("epoch")) state.epoch = params.get("epoch") || "ALL";
        if (params.has("topic")) state.topic = params.get("topic") || "ALL";
        if (params.has("kind")) state.kind = params.get("kind") || "ALL";
        if (params.has("from")) state.dateFrom = params.get("from") || "";
        if (params.has("to")) state.dateTo = params.get("to") || "";
        if (params.get("sort") === "asc" || params.get("sort") === "desc") {
          state.sort = params.get("sort");
        }
        if (params.get("view") === "daily" || params.get("view") === "stream") {
          state.view = params.get("view");
        }
      }

      function syncUrlParams() {
        const params = new URLSearchParams();
        if (state.focusEntry) {
          params.set("entry", state.focusEntry);
        } else {
          if (state.query.trim()) params.set("q", state.query.trim());
          if (state.epoch !== "ALL") params.set("epoch", state.epoch);
          if (state.topic !== "ALL") params.set("topic", state.topic);
          if (state.kind !== "ALL") params.set("kind", state.kind);
          if (state.dateFrom) params.set("from", state.dateFrom);
          if (state.dateTo) params.set("to", state.dateTo);
          if (state.sort !== "desc") params.set("sort", state.sort);
          if (state.view !== "stream") params.set("view", state.view);
        }
        const qs = params.toString();
        const nextUrl = qs ? `${window.location.pathname}?${qs}` : window.location.pathname;
        window.history.replaceState(null, "", nextUrl);
      }

      function syncControlValues() {
        els.search.value = state.query;
        els.clearQuery.classList.toggle("visible", state.query.length > 0);
        if (els.topicFilter) els.topicFilter.value = state.topic;
        els.kindFilter.value = state.kind;
        els.dateFrom.value = state.dateFrom;
        els.dateTo.value = state.dateTo;
        els.sortOrder.value = state.sort;
        if (els.filterInternalLogs) {
          els.filterInternalLogs.classList.toggle("active", state.kind === "internal_log");
        }
        if (els.toggleFilters) {
          const activeFilterCount =
            (state.topic !== "ALL" ? 1 : 0) +
            (state.kind !== "ALL" ? 1 : 0) +
            (state.dateFrom ? 1 : 0) +
            (state.dateTo ? 1 : 0) +
            (state.sort !== "desc" ? 1 : 0);
          els.toggleFilters.textContent = activeFilterCount > 0 ? `Filters (${activeFilterCount})` : "Filters";
          els.toggleFilters.classList.toggle("active", activeFilterCount > 0 || (els.filtersDrawer && els.filtersDrawer.classList.contains("open")));
        }
        if (els.viewStreamBtn && els.viewDailyBtn) {
          els.viewStreamBtn.classList.toggle("active", state.view === "stream");
          els.viewDailyBtn.classList.toggle("active", state.view === "daily");
        }
        if (els.focusBanner) {
          els.focusBanner.classList.toggle("visible", Boolean(state.focusEntry));
          if (state.focusEntry) {
            els.focusBannerText.textContent = `Focused Record: ${state.focusEntry}`;
          }
        }
      }

      function populateTopics() {
        if (!state.index || !els.topicFilter) return;
        const current = state.topic;
        const options = ['<option value="ALL">All Global Topics</option>'];
        for (const tp of state.index.topics || []) {
          options.push(`<option value="${escapeHtml(tp)}">${escapeHtml(tp)}</option>`);
        }
        els.topicFilter.innerHTML = options.join("");
        els.topicFilter.value = current;
      }

      function renderEpochPills() {
        if (!state.index) return;
        const total = state.index.total_entries;
        const buttons = [
          `<button type="button" class="pill-btn ${state.epoch === "ALL" ? "active" : ""}" data-epoch="ALL">All Cycles <span class="pill-count">(${total})</span></button>`,
        ];
        for (const ep of state.index.epochs) {
          const active = state.epoch === ep.key ? "active" : "";
          buttons.push(
            `<button type="button" class="pill-btn ${active}" data-epoch="${escapeHtml(ep.key)}">${escapeHtml(ep.label)} <span class="pill-count">(${ep.count})</span></button>`
          );
        }
        els.epochPills.innerHTML = buttons.join("");
      }

      function renderEpochBanner() {
        if (!state.index || state.epoch === "ALL") {
          els.epochBanner.classList.remove("visible");
          return;
        }
        const ep = state.index.epochs.find((item) => item.key === state.epoch);
        if (!ep) {
          els.epochBanner.classList.remove("visible");
          return;
        }
        els.epochBannerTitle.textContent = ep.title;
        els.epochBannerSubject.textContent = ep.subject || "";
        els.epochBanner.classList.add("visible");
      }

      function renderCard(entry, tokens) {
        const kindClass = `kind-${entry.kind}`;
        const kindLabel = KIND_LABELS[entry.kind] || entry.kind;
        const paragraphs = String(entry.body || "")
          .split(/\n\s*\n/)
          .filter((p) => p.trim());

        const bodyHtml = paragraphs
          .map((para) => {
            const isInf = para.trim().startsWith("[Inference]");
            const cls = isInf ? "intercept-para inference-para" : "intercept-para";
            return `<p class="${cls}">${highlightText(para, tokens, true)}</p>`;
          })
          .join("");

        let signalsHtml = "";
        if (entry.signals && entry.signals.length > 0) {
          const items = entry.signals
            .map((sig) => {
              const outlet = highlightText(sig.outlet, tokens, false);
              if (sig.url) {
                const safeUrl = escapeHtml(sig.url);
                let disp = sig.url;
                try {
                  const u = new URL(sig.url);
                  const host = u.hostname.replace(/^www\./, "");
                  const path = u.pathname.replace(/\/$/, "");
                  disp = path ? `${host}${path}` : host;
                  if (disp.length > 68) disp = disp.slice(0, 65).replace(/[/-]+$/, "") + "...";
                } catch (_) {}
                return `<li><span class="sig-outlet">${outlet}</span>: <a href="${safeUrl}" target="_blank" rel="noopener noreferrer">${escapeHtml(disp)}</a></li>`;
              }
              return `<li>${outlet}</li>`;
            })
            .join("");
          const sigCount = entry.signals.length;
          const barsOn = Math.min(4, Math.max(1, sigCount));
          const sigLabel = sigCount >= 4 ? `High Corroboration (${sigCount})` : sigCount === 3 ? "Multi-Source (3)" : sigCount === 2 ? "Corroborated (2)" : "Single Signal (1)";
          let barsHtml = "";
          for (let bi = 0; bi < 4; bi++) barsHtml += bi < barsOn ? '<i class="on"></i>' : '<i></i>';
          const headingHtml = `<div class="signals-heading"><span>VERIFIED SIGNALS</span><span class="signal-meter" title="Corroboration strength: ${sigCount} linked ${sigCount === 1 ? "source" : "sources"}"><span class="sig-bars" aria-hidden="true">${barsHtml}</span><span class="sig-label">${escapeHtml(sigLabel)}</span></span></div>`;
          signalsHtml = `<div class="signals-block">${headingHtml}<ul class="signals-list">${items}</ul></div>`;
        }

        const badgeBits = [];
        for (const tp of entry.topics || []) {
          badgeBits.push(`<button type="button" class="topic-badge" data-topic="${escapeHtml(tp)}">${escapeHtml(tp)}</button>`);
        }
        const tagsHtml = badgeBits.length > 0 ? `<div class="card-tags">${badgeBits.join("")}</div>` : "";

        const contextParts = [escapeHtml(entry.epoch_title)];
        if (entry.month_heading) contextParts.push(escapeHtml(entry.month_heading));
        const statusBadge = entry.status
          ? `<span class="status-pill">Status: ${highlightText(entry.status, tokens, false)}</span>`
          : "";

        return `
          <article class="intercept-card ${kindClass}" id="entry-${escapeHtml(entry.id)}">
            <header class="card-meta">
              <div class="meta-left">
                <button type="button" class="log-id log-id-btn" data-focus="${escapeHtml(entry.id)}" title="Open direct link to this record">${highlightText(entry.id, tokens, false)}</button>
                <span class="kind-badge">${escapeHtml(kindLabel)}</span>
                ${statusBadge}
              </div>
              <div class="meta-right">
                <time class="log-time" datetime="${escapeHtml(entry.date)}">${highlightText(entry.date_range, tokens, false)}</time>
                <button type="button" class="share-btn" data-quote="${escapeHtml(entry.id)}" title="Copy ready-to-post quote snippet">Quote</button>
                <button type="button" class="share-btn" data-card="${escapeHtml(entry.id)}" title="Download 1200x675 dark-mode share card PNG">Card PNG</button>
                <button type="button" class="share-btn" data-share="${escapeHtml(entry.id)}" title="Copy direct link">Link</button>
              </div>
            </header>
            <div class="card-context">${contextParts.join(" // ")}</div>
            <h2 class="card-title"><a href="/entry/${escapeHtml(entrySlug(entry.id))}">${highlightText(entry.title, tokens, false)}</a></h2>
            <div class="card-body">${bodyHtml}${signalsHtml}</div>
            ${tagsHtml}
          </article>`;
      }

      function filterEntries() {
        if (!state.index) return [];
        if (state.focusEntry) {
          const target = state.focusEntry.toLowerCase();
          return state.index.entries.filter((e) => e.id.toLowerCase() === target);
        }
        const tokens = parseQueryTokens(state.query);
        const matches = state.index.entries.filter((entry) => {
          if (state.epoch !== "ALL" && entry.epoch_key !== state.epoch) return false;
          if (state.topic !== "ALL" && !(entry.topics || []).includes(state.topic)) return false;
          if (state.kind !== "ALL" && entry.kind !== state.kind) return false;
          if (state.dateFrom && entry.date < state.dateFrom) return false;
          if (state.dateTo && entry.date > state.dateTo) return false;
          if (tokens.length > 0) {
            for (const tok of tokens) {
              if (!entry._haystack.includes(tok)) return false;
            }
          }
          return true;
        });

        matches.sort((a, b) => {
          if (a.sort_key === b.sort_key) return 0;
          return state.sort === "asc"
            ? a.sort_key < b.sort_key ? -1 : 1
            : a.sort_key > b.sort_key ? -1 : 1;
        });

        return matches;
      }

      function renderDailyBriefing(matches, tokens) {
        const groups = [];
        const byDate = new Map();
        for (const entry of matches) {
          if (!byDate.has(entry.date)) {
            const g = { date: entry.date, entries: [] };
            byDate.set(entry.date, g);
            groups.push(g);
          }
          byDate.get(entry.date).entries.push(entry);
        }

        const shownDays = Math.min(state.visibleCount, groups.length);
        const slice = groups.slice(0, shownDays);
        const cards = slice.map((g, idx) => {
          const topics = Array.from(new Set(g.entries.flatMap((e) => e.topics || []))).slice(0, 4);
          const topicBadges = topics
            .map((tp) => `<button type="button" class="topic-badge" data-topic="${escapeHtml(tp)}">${escapeHtml(tp)}</button>`)
            .join("");
          const headlines = g.entries
            .map(
              (e) =>
                `<li><span class="briefing-hl-code">[${escapeHtml(e.id)}]</span>${highlightText(e.title, tokens, false)}</li>`
            )
            .join("");
          const expanded = idx === 0;
          const entriesHtml = g.entries.map((e) => renderCard(e, tokens)).join("");
          const baseCoord = g.entries[0].id.replace(/-\d+$/, "").replace(/-INT\d*$/, "");
          const showSummaryList = g.entries.length > 1;
          return `
            <section class="briefing-day">
              <header class="briefing-day-header">
                <div class="briefing-day-title">
                  <span class="log-id">${escapeHtml(g.date)}</span>
                  <span class="kind-badge">${escapeHtml(baseCoord)}</span>
                  <span>${g.entries.length} ${g.entries.length === 1 ? "report" : "reports"}</span>
                </div>
                <button type="button" class="internal-log-toggle briefing-toggle-btn" data-briefing-idx="${idx}">${expanded ? "Hide Full Reports" : "Read Full Reports"}</button>
              </header>
              ${showSummaryList ? `<ul class="briefing-headlines">${headlines}</ul>` : ""}
              ${showSummaryList && topicBadges ? `<div class="card-tags" style="margin-top:0.35rem;">${topicBadges}</div>` : ""}
              <div class="briefing-entries ${expanded ? "" : "collapsed"}" id="briefing-body-${idx}">${entriesHtml}</div>
            </section>`;
        });

        return { html: cards.join(""), totalDays: groups.length, shownDays };
      }

      function render() {
        if (!state.index) return;
        syncControlValues();
        renderEpochPills();
        renderEpochBanner();
        syncUrlParams();

        const tokens = parseQueryTokens(state.query);
        const matches = filterEntries();
        const total = matches.length;

        if (total === 0) {
          els.resultsSummary.innerHTML = `<strong>0</strong> matching records found across ${state.index.total_entries} indexed entries`;
          els.results.innerHTML =
            '<article class="intercept-card empty-state"><p>NO ARCHIVE RECORDS MATCH THE CURRENT QUERY PARAMETERS. TRY BROADENING YOUR KEYWORDS OR RESETTING FILTERS.</p></article>';
          els.pagination.innerHTML = "";
          return;
        }

        if (state.view === "daily" && !state.focusEntry) {
          const daily = renderDailyBriefing(matches, tokens);
          els.resultsSummary.innerHTML = `Daily Briefing: showing <strong>${daily.shownDays}</strong> of <strong>${daily.totalDays}</strong> days (${total} total records)`;
          els.results.innerHTML = daily.html;
          if (daily.shownDays < daily.totalDays) {
            const rem = daily.totalDays - daily.shownDays;
            els.pagination.innerHTML = `<button type="button" id="load-more-btn" class="load-more-btn">Load ${Math.min(PAGE_SIZE, rem)} More Days (${rem} remaining)</button>`;
          } else {
            els.pagination.innerHTML = "";
          }
          return;
        }

        const shown = Math.min(state.visibleCount, total);
        const slice = matches.slice(0, shown);
        const spanText =
          state.sort === "asc"
            ? `${slice[0].date} → ${slice[slice.length - 1].date}`
            : `${slice[slice.length - 1].date} → ${slice[0].date}`;

        els.resultsSummary.innerHTML = `Showing <strong>${shown}</strong> of <strong>${total}</strong> matching records (<span style="white-space:nowrap;">${escapeHtml(spanText)}</span>)`;
        els.results.innerHTML = slice.map((entry) => renderCard(entry, tokens)).join("");

        if (shown < total) {
          const remaining = total - shown;
          const nextBatch = Math.min(PAGE_SIZE, remaining);
          let buttons = `<button type="button" id="load-more-btn" class="load-more-btn">Load ${nextBatch} More (${remaining} remaining)</button>`;
          if (total <= 200) {
            buttons += `<button type="button" id="show-all-btn" class="load-more-btn">Show All ${total}</button>`;
          }
          els.pagination.innerHTML = buttons;
        } else {
          els.pagination.innerHTML = "";
        }
      }

      let searchTimer = null;
      els.search.addEventListener("input", () => {
        state.query = els.search.value;
        state.visibleCount = PAGE_SIZE;
        els.clearQuery.classList.toggle("visible", state.query.length > 0);
        clearTimeout(searchTimer);
        searchTimer = setTimeout(render, 90);
      });

      els.clearQuery.addEventListener("click", () => {
        state.query = "";
        state.visibleCount = PAGE_SIZE;
        render();
        els.search.focus();
      });

      els.epochPills.addEventListener("click", (ev) => {
        const btn = ev.target.closest("[data-epoch]");
        if (!btn) return;
        state.epoch = btn.dataset.epoch;
        state.visibleCount = PAGE_SIZE;
        render();
      });

      if (els.topicFilter) {
        els.topicFilter.addEventListener("change", () => {
          state.focusEntry = "";
          state.topic = els.topicFilter.value;
          state.visibleCount = PAGE_SIZE;
          render();
        });
      }

      els.kindFilter.addEventListener("change", () => {
        state.focusEntry = "";
        state.kind = els.kindFilter.value;
        state.visibleCount = PAGE_SIZE;
        render();
      });

      els.dateFrom.addEventListener("change", () => {
        state.dateFrom = els.dateFrom.value;
        state.visibleCount = PAGE_SIZE;
        render();
      });

      els.dateTo.addEventListener("change", () => {
        state.dateTo = els.dateTo.value;
        state.visibleCount = PAGE_SIZE;
        render();
      });

      els.sortOrder.addEventListener("change", () => {
        state.sort = els.sortOrder.value;
        state.visibleCount = PAGE_SIZE;
        render();
      });

      function copyTextToClipboard(text) {
        if (navigator.clipboard && navigator.clipboard.writeText) {
          return navigator.clipboard.writeText(text).catch(() => {});
        }
        const ta = document.createElement("textarea");
        ta.value = text;
        ta.style.position = "fixed";
        ta.style.opacity = "0";
        document.body.appendChild(ta);
        ta.select();
        try { document.execCommand("copy"); } catch (_) {}
        ta.remove();
        return Promise.resolve();
      }

      function wrapCanvasLines(ctx, text, maxWidth, maxLines) {
        const words = String(text || "").replace(/\s+/g, " ").trim().split(" ");
        const lines = [];
        let cur = "";
        for (const w of words) {
          const next = cur ? cur + " " + w : w;
          if (ctx.measureText(next).width > maxWidth && cur) {
            lines.push(cur);
            cur = w;
            if (lines.length >= maxLines) break;
          } else {
            cur = next;
          }
        }
        if (cur && lines.length < maxLines) {
          lines.push(cur);
        } else if (lines.length === maxLines && words.length > 0) {
          const last = lines[maxLines - 1];
          lines[maxLines - 1] = last.length > 3 ? last.replace(/[.,;:\s]+$/, "") + "..." : last;
        }
        return lines;
      }

      function downloadShareCardPng(entry) {
        const W = 1200;
        const H = 675;
        const canvas = document.createElement("canvas");
        canvas.width = W;
        canvas.height = H;
        const ctx = canvas.getContext("2d");
        if (!ctx) return;

        const isInternal = entry.kind === "internal_log";
        const accent = isInternal ? "#f2c14e" : "#45e6a8";

        // Background
        ctx.fillStyle = "#070b0a";
        ctx.fillRect(0, 0, W, H);

        // Subtle orbital grid
        ctx.strokeStyle = "rgba(69, 230, 168, 0.06)";
        ctx.lineWidth = 1;
        for (let x = 0; x < W; x += 40) {
          ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, H); ctx.stroke();
        }
        for (let y = 0; y < H; y += 40) {
          ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke();
        }

        // Main card frame
        const pad = 44;
        ctx.fillStyle = "#0c1412";
        ctx.fillRect(pad, pad, W - pad * 2, H - pad * 2);
        ctx.strokeStyle = isInternal ? "rgba(242, 193, 78, 0.55)" : "#2e6052";
        ctx.lineWidth = 2;
        ctx.strokeRect(pad, pad, W - pad * 2, H - pad * 2);

        // Top accent bar
        ctx.fillStyle = accent;
        ctx.fillRect(pad, pad, W - pad * 2, 5);

        const mono = '"Cascadia Code", "JetBrains Mono", Consolas, monospace';
        const innerX = pad + 42;
        const innerW = W - (pad + 42) * 2;

        // Top status header
        ctx.fillStyle = accent;
        ctx.beginPath();
        ctx.arc(innerX + 6, pad + 44, 6, 0, Math.PI * 2);
        ctx.fill();

        ctx.font = `700 18px ${mono}`;
        ctx.fillStyle = accent;
        ctx.fillText(
          isInternal ? "DIRECTIVE 88-ALPHA // OBSERVER INTERNAL LOG" : "DIRECTIVE 88-ALPHA // ORBITAL INTERCEPT",
          innerX + 22,
          pad + 50
        );

        ctx.font = `600 18px ${mono}`;
        ctx.fillStyle = "#84a498";
        const dateStr = String(entry.date_range || entry.date || "");
        const dateW = ctx.measureText(dateStr).width;
        ctx.fillText(dateStr, W - pad - 42 - dateW, pad + 50);

        // Coordinate badge pill
        const idText = `[${entry.id}]`;
        ctx.font = `700 20px ${mono}`;
        const idW = ctx.measureText(idText).width + 22;
        ctx.fillStyle = isInternal ? "rgba(242, 193, 78, 0.14)" : "rgba(69, 230, 168, 0.14)";
        ctx.fillRect(innerX, pad + 72, idW, 34);
        ctx.strokeStyle = accent;
        ctx.lineWidth = 1;
        ctx.strokeRect(innerX, pad + 72, idW, 34);
        ctx.fillStyle = accent;
        ctx.fillText(idText, innerX + 11, pad + 96);

        // Headline
        ctx.font = `700 30px ${mono}`;
        ctx.fillStyle = "#f0faf6";
        const hlLines = wrapCanvasLines(ctx, entry.title, innerW, 2);
        let y = pad + 150;
        for (const ln of hlLines) {
          ctx.fillText(ln, innerX, y);
          y += 38;
        }

        // Split Fact vs [Inference]
        const paras = String(entry.body || "").split(/\n\s*\n/).map((p) => p.trim()).filter(Boolean);
        const factPara = paras.find((p) => !p.startsWith("[Inference]")) || "";
        const infPara = paras.find((p) => p.startsWith("[Inference]")) || (paras.length > 1 ? paras[1] : "");

        y += 10;
        if (factPara) {
          ctx.font = `400 20px ${mono}`;
          ctx.fillStyle = "#d7e7e0";
          const factLines = wrapCanvasLines(ctx, factPara, innerW, infPara ? 4 : 7);
          for (const ln of factLines) {
            ctx.fillText(ln, innerX, y);
            y += 30;
          }
          y += 14;
        }

        if (infPara && y < H - pad - 120) {
          ctx.font = `400 19px ${mono}`;
          const maxInfLines = Math.max(2, Math.floor((H - pad - 105 - y) / 28));
          const infLines = wrapCanvasLines(ctx, infPara, innerW - 34, Math.min(4, maxInfLines));
          const boxH = infLines.length * 28 + 26;
          ctx.fillStyle = "rgba(242, 193, 78, 0.08)";
          ctx.fillRect(innerX, y - 20, innerW, boxH);
          ctx.fillStyle = "#f2c14e";
          ctx.fillRect(innerX, y - 20, 4, boxH);
          ctx.fillStyle = "#f4e6c2";
          let iy = y + 8;
          for (const ln of infLines) {
            ctx.fillText(ln, innerX + 20, iy);
            iy += 28;
          }
        }

        // Footer divider & watermark
        const footY = H - pad - 30;
        ctx.strokeStyle = "#1e3a32";
        ctx.lineWidth = 1;
        ctx.beginPath();
        ctx.moveTo(innerX, footY - 26);
        ctx.lineTo(W - pad - 42, footY - 26);
        ctx.stroke();

        ctx.font = `600 17px ${mono}`;
        ctx.fillStyle = "#45e6a8";
        ctx.fillText("directive88.org", innerX, footY);

        ctx.fillStyle = "#84a498";
        const rightFoot = "OBSERVER UNIT 11-GAMMA // SOL-3 ARCHIVE";
        ctx.fillText(rightFoot, W - pad - 42 - ctx.measureText(rightFoot).width, footY);

        const link = document.createElement("a");
        link.download = `directive-88-${entry.id.replace(/[^a-zA-Z0-9._-]/g, "_")}.png`;
        link.href = canvas.toDataURL("image/png");
        link.click();
      }

      els.results.addEventListener("click", (ev) => {
        const quoteBtn = ev.target.closest(".share-btn[data-quote]");
        if (quoteBtn && state.index) {
          const id = quoteBtn.dataset.quote;
          const entry = state.index.entries.find((e) => e.id === id);
          if (entry) {
            const url = entryPermalink(id);
            const paras = String(entry.body || "").split(/\n\s*\n/).map((p) => p.trim()).filter(Boolean);
            const inf = paras.find((p) => p.startsWith("[Inference]")) || paras[0] || "";
            const snippet = inf.length > 220 ? inf.slice(0, 217).replace(/\s+\S*$/, "").replace(/[.,;:\s]+$/, "") + "..." : inf;
            const text = `[${entry.id}] ${entry.title}\n\n${snippet}\n\n${url}`;
            copyTextToClipboard(text);
            trackEntryView(id);
            const orig = quoteBtn.textContent;
            quoteBtn.textContent = "Quoted!";
            setTimeout(() => { quoteBtn.textContent = orig; }, 1400);
          }
          return;
        }

        const cardBtn = ev.target.closest(".share-btn[data-card]");
        if (cardBtn && state.index) {
          const id = cardBtn.dataset.card;
          const entry = state.index.entries.find((e) => e.id === id);
          if (entry) {
            downloadShareCardPng(entry);
            trackEntryView(id);
            const orig = cardBtn.textContent;
            cardBtn.textContent = "Saved!";
            setTimeout(() => { cardBtn.textContent = orig; }, 1400);
          }
          return;
        }

        const shareBtn = ev.target.closest(".share-btn[data-share]");
        if (shareBtn) {
          const id = shareBtn.dataset.share;
          const url = entryPermalink(id);
          copyTextToClipboard(url);
          trackEntryView(id);
          const orig = shareBtn.textContent;
          shareBtn.textContent = "Copied!";
          setTimeout(() => { shareBtn.textContent = orig; }, 1400);
          return;
        }

        const focusBtn = ev.target.closest(".log-id-btn[data-focus]");
        if (focusBtn) {
          state.focusEntry = focusBtn.dataset.focus;
          trackEntryView(state.focusEntry);
          render();
          window.scrollTo({ top: els.focusBanner.getBoundingClientRect().top + window.scrollY - 24, behavior: "smooth" });
          return;
        }

        const toggleBriefing = ev.target.closest(".briefing-toggle-btn[data-briefing-idx]");
        if (toggleBriefing) {
          const idx = toggleBriefing.dataset.briefingIdx;
          const bodyEl = document.getElementById(`briefing-body-${idx}`);
          if (bodyEl) {
            const collapsed = bodyEl.classList.toggle("collapsed");
            toggleBriefing.textContent = collapsed ? "Read Full Reports" : "Hide Full Reports";
          }
          return;
        }

        const topicBtn = ev.target.closest(".topic-badge[data-topic]");
        if (topicBtn) {
          const chosen = topicBtn.dataset.topic;
          state.focusEntry = "";
          state.topic = state.topic === chosen ? "ALL" : chosen;
          state.visibleCount = PAGE_SIZE;
          render();
          window.scrollTo({ top: els.search.getBoundingClientRect().top + window.scrollY - 24, behavior: "smooth" });
          return;
        }
      });

      els.pagination.addEventListener("click", (ev) => {
        if (ev.target.id === "load-more-btn") {
          state.visibleCount += PAGE_SIZE;
          render();
        } else if (ev.target.id === "show-all-btn") {
          state.visibleCount = 10000;
          render();
        }
      });

      els.resetBtn.addEventListener("click", () => {
        state.focusEntry = "";
        state.query = "";
        state.epoch = "ALL";
        state.topic = "ALL";
        state.kind = "ALL";
        state.dateFrom = "";
        state.dateTo = "";
        state.sort = "desc";
        state.view = "stream";
        state.visibleCount = PAGE_SIZE;
        render();
      });

      if (els.exitFocusBtn) {
        els.exitFocusBtn.addEventListener("click", () => {
          state.focusEntry = "";
          render();
        });
      }

      if (els.viewStreamBtn) {
        els.viewStreamBtn.addEventListener("click", () => {
          state.focusEntry = "";
          state.view = "stream";
          state.visibleCount = PAGE_SIZE;
          render();
        });
      }

      if (els.viewDailyBtn) {
        els.viewDailyBtn.addEventListener("click", () => {
          state.focusEntry = "";
          state.view = "daily";
          state.visibleCount = PAGE_SIZE;
          render();
        });
      }

      if (els.todayBriefing) {
        els.todayBriefing.addEventListener("click", () => {
          state.focusEntry = "";
          state.query = "";
          state.epoch = "ALL";
          state.topic = "ALL";
          state.kind = "ALL";
          state.dateFrom = "";
          state.dateTo = "";
          state.sort = "desc";
          state.view = "daily";
          state.visibleCount = PAGE_SIZE;
          render();
          window.scrollTo({ top: els.resultsSummary.getBoundingClientRect().top + window.scrollY - 24, behavior: "smooth" });
        });
      }

      els.jumpCovid.addEventListener("click", () => {
        state.focusEntry = "";
        state.query = "";
        state.epoch = "ALL";
        state.topic = "ALL";
        state.kind = "ALL";
        state.dateFrom = "2019-12-24";
        state.dateTo = "2020-12-31";
        state.sort = "asc";
        state.view = "stream";
        state.visibleCount = PAGE_SIZE;
        render();
      });

      function openGlossaryModal() {
        if (els.glossaryBackdrop) els.glossaryBackdrop.classList.add("open");
      }

      function closeGlossaryModal() {
        if (els.glossaryBackdrop) els.glossaryBackdrop.classList.remove("open");
      }

      if (els.openGlossary) els.openGlossary.addEventListener("click", openGlossaryModal);
      if (els.closeGlossary) els.closeGlossary.addEventListener("click", closeGlossaryModal);
      if (els.glossaryBackdrop) {
        els.glossaryBackdrop.addEventListener("click", (ev) => {
          if (ev.target === els.glossaryBackdrop) closeGlossaryModal();
        });
      }

      function showInternalLogs(scrollToFeed) {
        if (state.kind === "internal_log" && !scrollToFeed) {
          state.kind = "ALL";
        } else {
          state.kind = "internal_log";
          state.epoch = "ALL";
        }
        state.visibleCount = PAGE_SIZE;
        render();
        if (scrollToFeed) {
          window.scrollTo({ top: els.resultsSummary.getBoundingClientRect().top + window.scrollY - 24, behavior: "smooth" });
        }
      }

      if (els.filterInternalLogs) {
        els.filterInternalLogs.addEventListener("click", () => showInternalLogs(false));
      }

      if (els.viewAllInternal) {
        els.viewAllInternal.addEventListener("click", () => showInternalLogs(true));
      }

      if (els.toggleFilters && els.filtersDrawer) {
        els.toggleFilters.addEventListener("click", () => {
          const isOpen = els.filtersDrawer.classList.toggle("open");
          els.toggleFilters.setAttribute("aria-expanded", String(isOpen));
          syncControlValues();
        });
      }

      if (els.toggleInternal && els.featuredLogBody) {
        els.toggleInternal.addEventListener("click", () => {
          const isCollapsed = els.featuredLogBody.classList.toggle("collapsed");
          els.toggleInternal.textContent = isCollapsed ? "Expand" : "Collapse";
          els.toggleInternal.setAttribute("aria-expanded", String(!isCollapsed));
        });
      }

      document.addEventListener("keydown", (ev) => {
        if (ev.key === "Escape" && els.glossaryBackdrop && els.glossaryBackdrop.classList.contains("open")) {
          closeGlossaryModal();
          return;
        }
        if (ev.key === "/" && document.activeElement !== els.search && document.activeElement.tagName !== "INPUT" && document.activeElement.tagName !== "SELECT") {
          ev.preventDefault();
          els.search.focus();
        } else if (ev.key === "Escape" && document.activeElement === els.search && state.query) {
          state.query = "";
          state.visibleCount = PAGE_SIZE;
          render();
        }
      });

      const VALID_THEMES = new Set(["phosphor", "amber", "slate", "violet", "dark", "manual"]);

      function loadReaderPrefs() {
        try {
          const raw = window.localStorage.getItem("d88_reader_prefs");
          if (!raw) return { theme: "phosphor", size: "normal", font: "mono", scan: "on" };
          const parsed = JSON.parse(raw);
          return {
            theme: VALID_THEMES.has(parsed.theme) ? parsed.theme : "phosphor",
            size: parsed.size === "large" ? "large" : "normal",
            font: parsed.font === "sans" ? "sans" : "mono",
            scan: parsed.scan === "off" ? "off" : "on",
          };
        } catch (_) {
          return { theme: "phosphor", size: "normal", font: "mono", scan: "on" };
        }
      }

      const readerPrefs = loadReaderPrefs();

      function applyReaderPrefs() {
        document.documentElement.dataset.theme = readerPrefs.theme;
        document.body.classList.toggle("text-large", readerPrefs.size === "large");
        document.body.classList.toggle("font-sans", readerPrefs.font === "sans");
        document.body.classList.toggle("no-scanlines", readerPrefs.scan === "off" || readerPrefs.theme === "manual");
        if (els.readerPrefsBar) {
          els.readerPrefsBar.querySelectorAll("[data-pref-theme]").forEach((b) => {
            b.classList.toggle("active", b.dataset.prefTheme === readerPrefs.theme);
          });
          els.readerPrefsBar.querySelectorAll("[data-pref-size]").forEach((b) => {
            b.classList.toggle("active", b.dataset.prefSize === readerPrefs.size);
          });
          els.readerPrefsBar.querySelectorAll("[data-pref-font]").forEach((b) => {
            b.classList.toggle("active", b.dataset.prefFont === readerPrefs.font);
          });
          els.readerPrefsBar.querySelectorAll("[data-pref-scan]").forEach((b) => {
            b.classList.toggle("active", b.dataset.prefScan === readerPrefs.scan);
          });
        }
        try {
          window.localStorage.setItem("d88_reader_prefs", JSON.stringify(readerPrefs));
        } catch (_) {}
      }

      function initOrbitalTelemetry() {
        const sweepEl = document.getElementById("next-sweep-countdown");
        const subEl = document.getElementById("orbital-subpoint");
        const readoutEl = document.getElementById("orbit-coords-readout");
        const sectorEl = document.getElementById("orbit-sector-readout");
        const transEl = document.getElementById("orbit-transition-readout");
        const orbitNumEl = document.getElementById("orbit-num-badge");
        const phaseBadge = document.getElementById("orbit-phase-badge");
        const twilightEl = document.getElementById("orbit-twilight-path");
        const nightEl = document.getElementById("orbit-night-path");
        const sunGroup = document.getElementById("orbit-sun-group");
        const footprintEl = document.getElementById("orbit-footprint");
        const nadirEl = document.getElementById("orbit-nadir");
        const pastEl = document.getElementById("orbit-track-past");
        const nextEl = document.getElementById("orbit-track-next");
        const ticksGroup = document.getElementById("orbit-ticks-group");
        const satGroup = document.getElementById("orbit-sat-group");
        const chevronEl = document.getElementById("orbit-sat-chevron");
        const svgWrap = document.getElementById("orbit-svg-wrap");
        const svgEl = document.getElementById("orbit-svg");
        const hoverX = document.getElementById("orbit-hover-x");
        const hoverY = document.getElementById("orbit-hover-y");
        if (!sweepEl && !subEl && !satGroup) return;

        const DEG = Math.PI / 180;
        const INC = 51.6;
        const PERIOD_SEC = 92.8 * 60;
        const EPOCH0_MS = Date.UTC(2019, 11, 1, 0, 0, 0);
        const EARTH_ROT_DEG_PER_SEC = 360 / 86164;
        const REDUCED_MOTION = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
        let hoverState = null;

        function subpointAt(ms) {
          const tSec = ms / 1000;
          const phase = ((tSec % PERIOD_SEC) / PERIOD_SEC) * Math.PI * 2;
          const lat = Math.asin(Math.sin(INC * DEG) * Math.sin(phase)) / DEG;
          const orbitLon = Math.atan2(Math.cos(INC * DEG) * Math.sin(phase), Math.cos(phase)) / DEG;
          let lon = (orbitLon - tSec * EARTH_ROT_DEG_PER_SEC + 115.0) % 360;
          if (lon > 180) lon -= 360;
          if (lon < -180) lon += 360;
          return { lat, lon };
        }

        function solarSubpoint(ms) {
          const d = new Date(ms);
          const startOfYear = Date.UTC(d.getUTCFullYear(), 0, 1);
          const dayOfYear = (ms - startOfYear) / 86400000 + 1;
          const dec = -23.44 * Math.cos(((2 * Math.PI) / 365.24) * (dayOfYear + 10));
          const utcHours = d.getUTCHours() + d.getUTCMinutes() / 60 + d.getUTCSeconds() / 3600;
          let sunLon = (12 - utcHours) * 15;
          while (sunLon > 180) sunLon -= 360;
          while (sunLon < -180) sunLon += 360;
          return { lat: dec, lon: sunLon };
        }

        function isSunlit(sat, sun) {
          const sLat = sat.lat * DEG, sLon = sat.lon * DEG;
          const uLat = sun.lat * DEG, uLon = sun.lon * DEG;
          const cosAng = Math.sin(sLat) * Math.sin(uLat) + Math.cos(sLat) * Math.cos(uLat) * Math.cos(sLon - uLon);
          return cosAng > -0.34;
        }

        function nextLightTransitionMin(nowMs, curSunlit) {
          const sun = solarSubpoint(nowMs);
          for (let m = 1; m <= 94; m++) {
            if (isSunlit(subpointAt(nowMs + m * 60000), sun) !== curSunlit) return m;
          }
          return null;
        }

        function sectorFor(lat, lon) {
          if (lat >= 15 && lat <= 70 && lon >= -165 && lon <= -52) return "NORTH AMERICA";
          if (lat >= -56 && lat < 15 && lon >= -85 && lon <= -34) return "SOUTH AMERICA";
          if (lat >= 36 && lat <= 71 && lon >= -12 && lon <= 40) return "EUROPE";
          if (lat >= -36 && lat < 36 && lon >= -18 && lon <= 52) return "AFRICA";
          if (lat >= 12 && lat <= 42 && lon >= 34 && lon <= 63) return "MIDDLE EAST";
          if (lat >= 6 && lat <= 36 && lon > 63 && lon <= 95) return "SOUTH ASIA";
          if (lat >= 18 && lat <= 55 && lon > 95 && lon <= 150) return "EAST ASIA";
          if (lat >= -10 && lat < 18 && lon > 95 && lon <= 145) return "SE ASIA";
          if (lat >= 42 && lat <= 75 && lon > 40 && lon <= 180) return "EURASIA";
          if (lat >= -47 && lat <= -10 && lon >= 112 && lon <= 179) return "OCEANIA";
          if (lat < -56) return "SOUTHERN OCEAN";
          if (lat > 66) return "ARCTIC SECTOR";
          if (lon >= -75 && lon <= 20) return lat >= 0 ? "N. ATLANTIC" : "S. ATLANTIC";
          if (lon > 20 && lon <= 115) return "INDIAN OCEAN";
          return lat >= 0 ? "N. PACIFIC" : "S. PACIFIC";
        }

        function groundDistKm(a, b) {
          const dLat = (b.lat - a.lat) * DEG;
          const dLon = (b.lon - a.lon) * DEG;
          const h = Math.sin(dLat / 2) ** 2 + Math.cos(a.lat * DEG) * Math.cos(b.lat * DEG) * Math.sin(dLon / 2) ** 2;
          return Math.round(2 * 6371 * Math.asin(Math.min(1, Math.sqrt(h))));
        }

        function toSvg(pt) {
          return { x: pt.lon + 180, y: 90 - pt.lat };
        }

        function formatLatLon(lat, lon) {
          return `${Math.abs(lat).toFixed(1)}°${lat >= 0 ? "N" : "S"} · ${Math.abs(lon).toFixed(1)}°${lon >= 0 ? "E" : "W"}`;
        }

        function buildTrackPath(startMs, endMs, steps) {
          let d = "";
          let prevX = null;
          for (let i = 0; i <= steps; i++) {
            const ms = startMs + ((endMs - startMs) * i) / steps;
            const pt = toSvg(subpointAt(ms));
            const cmd = prevX === null || Math.abs(pt.x - prevX) > 150 ? "M" : "L";
            d += `${cmd}${pt.x.toFixed(1)},${pt.y.toFixed(1)} `;
            prevX = pt.x;
          }
          return d.trim();
        }

        function buildTerminatorPath(sun, zenithShiftDeg) {
          const decRad = (Math.abs(sun.lat) < 0.25 ? (sun.lat >= 0 ? 0.25 : -0.25) : sun.lat) * DEG;
          const sinD = Math.sin(decRad);
          const cosD = Math.cos(decRad);
          const target = Math.sin(-zenithShiftDeg * DEG);
          const pts = [];
          for (let lon = -180; lon <= 180; lon += 4) {
            const h = (lon - sun.lon) * DEG;
            // Solve sin(lat)*sinD + cos(lat)*cosD*cos(h) = target
            const a = sinD;
            const b = cosD * Math.cos(h);
            const r = Math.hypot(a, b);
            let lat;
            if (r < 1e-6) {
              lat = sun.lat >= 0 ? -90 : 90;
            } else {
              const clamped = Math.max(-1, Math.min(1, target / r));
              const base = Math.atan2(a, b);
              // Pick root closest to standard terminator
              const r1 = Math.asin(clamped) - Math.atan2(b, a);
              const r2 = Math.PI - Math.asin(clamped) - Math.atan2(b, a);
              const norm = (v) => {
                while (v > Math.PI / 2) v -= Math.PI;
                while (v < -Math.PI / 2) v += Math.PI;
                return v;
              };
              const ref = Math.atan(-Math.cos(h) / Math.tan(decRad));
              const c1 = norm(r1), c2 = norm(r2);
              lat = (Math.abs(c1 - ref) <= Math.abs(c2 - ref) ? c1 : c2) / DEG;
            }
            pts.push(`${(lon + 180).toFixed(1)},${(90 - lat).toFixed(1)}`);
          }
          const nightEdgeY = sun.lat >= 0 ? "180" : "0";
          return `M0,${nightEdgeY} L${pts.join(" L")} L360,${nightEdgeY} Z`;
        }

        function buildClosedFootprintPath(sat, radiusDeg) {
          const lat1 = sat.lat * DEG;
          const lon1 = sat.lon * DEG;
          const ang = radiusDeg * DEG;
          const pts = [];
          for (let b = 0; b < 48; b++) {
            const brng = (b * 7.5) * DEG;
            const lat2 = Math.asin(Math.sin(lat1) * Math.cos(ang) + Math.cos(lat1) * Math.sin(ang) * Math.cos(brng));
            let lon2 = lon1 + Math.atan2(Math.sin(brng) * Math.sin(ang) * Math.cos(lat1), Math.cos(ang) - Math.sin(lat1) * Math.sin(lat2));
            let lonDeg = lon2 / DEG;
            while (lonDeg > 180) lonDeg -= 360;
            while (lonDeg < -180) lonDeg += 360;
            pts.push({ x: lonDeg + 180, y: 90 - lat2 / DEG });
          }
          // Check for antimeridian split
          let splits = 0;
          for (let i = 0; i < pts.length; i++) {
            const nxt = pts[(i + 1) % pts.length];
            if (Math.abs(nxt.x - pts[i].x) > 150) splits += 1;
          }
          if (splits === 0) {
            return "M" + pts.map((p) => `${p.x.toFixed(1)},${p.y.toFixed(1)}`).join(" L") + " Z";
          }
          // Render two clean clipped rings shifted +/-360 so clipPath cuts cleanly at 0 and 360!
          const unwrap = [pts[0]];
          for (let i = 1; i < pts.length; i++) {
            let x = pts[i].x;
            while (x - unwrap[i - 1].x > 180) x -= 360;
            while (x - unwrap[i - 1].x < -180) x += 360;
            unwrap.push({ x, y: pts[i].y });
          }
          const mk = (shift) => "M" + unwrap.map((p) => `${(p.x + shift).toFixed(1)},${p.y.toFixed(1)}`).join(" L") + " Z";
          return `${mk(0)} ${mk(360)} ${mk(-360)}`;
        }

        function formatNextSweep(nowMs) {
          const now = new Date(nowMs);
          const curUtcMin = now.getUTCHours() * 60 + now.getUTCMinutes();
          const curSec = now.getUTCSeconds();
          let nextSweepMin = Math.floor(curUtcMin / 120) * 120 + 15;
          if (nextSweepMin < curUtcMin || (nextSweepMin === curUtcMin && curSec > 0)) {
            nextSweepMin += 120;
          }
          let diffSec = (nextSweepMin - curUtcMin) * 60 - curSec;
          if (diffSec < 0) diffSec += 7200;
          const hh = String(Math.floor(diffSec / 3600)).padStart(2, "0");
          const mm = String(Math.floor((diffSec % 3600) / 60)).padStart(2, "0");
          const ss = String(diffSec % 60).padStart(2, "0");
          return `${hh}h ${mm}m ${ss}s`;
        }

        let lastCur = subpointAt(Date.now());
        let lastTrackDraw = 0;
        let lastSolarDraw = 0;
        let lastFootprintDraw = 0;
        let lastTransDraw = 0;
        let lastSunlitState = null;

        function renderReadout() {
          if (hoverState && readoutEl && sectorEl) {
            const dist = groundDistKm(lastCur, hoverState);
            readoutEl.textContent = `CUR ${formatLatLon(hoverState.lat, hoverState.lon)}`;
            sectorEl.textContent = `RNG ${dist.toLocaleString()} KM`;
            return;
          }
          if (readoutEl) readoutEl.textContent = formatLatLon(lastCur.lat, lastCur.lon);
          if (sectorEl) sectorEl.textContent = `OVER: ${sectorFor(lastCur.lat, lastCur.lon)}`;
        }

        if (svgEl && svgWrap) {
          svgEl.addEventListener("mousemove", (ev) => {
            const rect = svgEl.getBoundingClientRect();
            if (!rect.width || !rect.height) return;
            const x = Math.max(0, Math.min(360, ((ev.clientX - rect.left) / rect.width) * 360));
            const y = Math.max(0, Math.min(180, ((ev.clientY - rect.top) / rect.height) * 180));
            hoverState = { lat: 90 - y, lon: x - 180 };
            svgWrap.classList.add("hovering");
            if (hoverX) { hoverX.setAttribute("x1", x.toFixed(1)); hoverX.setAttribute("x2", x.toFixed(1)); }
            if (hoverY) { hoverY.setAttribute("y1", y.toFixed(1)); hoverY.setAttribute("y2", y.toFixed(1)); }
            renderReadout();
          });
          svgEl.addEventListener("mouseleave", () => {
            hoverState = null;
            svgWrap.classList.remove("hovering");
            renderReadout();
          });
        }

        function updateTelemetry(forceFull = false) {
          if (!forceFull && document.hidden) return;
          const nowMs = Date.now();
          if (sweepEl) sweepEl.textContent = formatNextSweep(nowMs);

          const cur = subpointAt(nowMs);
          lastCur = cur;
          const ahead = subpointAt(nowMs + 15000);
          const sun = solarSubpoint(nowMs);
          const sunlit = isSunlit(cur, sun);

          const orbitNum = Math.floor((nowMs - EPOCH0_MS) / (PERIOD_SEC * 1000));
          if (orbitNumEl) orbitNumEl.textContent = `ORB #${orbitNum.toLocaleString()}`;
          if (subEl) subEl.textContent = formatLatLon(cur.lat, cur.lon).replace(" · ", " ");
          if (phaseBadge) {
            phaseBadge.textContent = sunlit ? "SUNLIT" : "ECLIPSE";
            phaseBadge.classList.toggle("eclipse", !sunlit);
          }
          if (transEl && (forceFull || sunlit !== lastSunlitState || nowMs - lastTransDraw > 15000)) {
            lastTransDraw = nowMs;
            lastSunlitState = sunlit;
            const mins = nextLightTransitionMin(nowMs, sunlit);
            transEl.textContent = mins ? `${sunlit ? "ECL IN" : "SUN IN"} ${mins}M` : "POLAR DAY";
          }
          renderReadout();

          const xy = toSvg(cur);
          const xy2 = toSvg(ahead);
          let dx = xy2.x - xy.x;
          if (dx > 180) dx -= 360;
          if (dx < -180) dx += 360;
          const dy = xy2.y - xy.y;
          const headingDeg = (Math.atan2(dy, dx) / DEG) + 90;

          if (satGroup) {
            satGroup.setAttribute("transform", `translate(${xy.x.toFixed(1)},${xy.y.toFixed(1)})`);
          }
          if (chevronEl) {
            chevronEl.setAttribute("transform", `rotate(${headingDeg.toFixed(1)})`);
          }
          if (forceFull || nowMs - lastFootprintDraw > 3000) {
            lastFootprintDraw = nowMs;
            if (footprintEl) {
              footprintEl.setAttribute("d", buildClosedFootprintPath(cur, 20));
            }
            if (nadirEl) {
              nadirEl.setAttribute("d", buildClosedFootprintPath(cur, 6.5));
            }
          }

          if (nightEl && twilightEl && (forceFull || nowMs - lastSolarDraw > 30000)) {
            lastSolarDraw = nowMs;
            twilightEl.setAttribute("d", buildTerminatorPath(sun, 0));
            nightEl.setAttribute("d", buildTerminatorPath(sun, 8));
            if (sunGroup) {
              const sxy = toSvg(sun);
              sunGroup.setAttribute("transform", `translate(${sxy.x.toFixed(1)},${sxy.y.toFixed(1)})`);
            }
          }

          if (pastEl && nextEl && (forceFull || nowMs - lastTrackDraw > 15000)) {
            lastTrackDraw = nowMs;
            pastEl.setAttribute("d", buildTrackPath(nowMs - 45 * 60000, nowMs, 64));
            nextEl.setAttribute("d", buildTrackPath(nowMs, nowMs + 92 * 60000, 110));
            if (ticksGroup) {
              const marks = [20, 40, 60].map((m) => {
                const mxy = toSvg(subpointAt(nowMs + m * 60000));
                const lx = mxy.x > 334 ? mxy.x - 19 : mxy.x + 3.5;
                const ly = mxy.y < 12 ? mxy.y + 7 : mxy.y - 3;
                return (
                  `<circle class="orbit-tick-dot" cx="${mxy.x.toFixed(1)}" cy="${mxy.y.toFixed(1)}" r="1.5"/>` +
                  `<text class="orbit-tick-label" x="${lx.toFixed(1)}" y="${ly.toFixed(1)}">+${m}M</text>`
                );
              });
              ticksGroup.innerHTML = marks.join("");
            }
          }
        }

        updateTelemetry(true);
        if (!REDUCED_MOTION) {
          window.setInterval(() => updateTelemetry(false), 1000);
          document.addEventListener("visibilitychange", () => {
            if (!document.hidden) updateTelemetry(true);
          });
        }
      }

      function renderTelemetryChart() {
        if (!state.index || !els.telemetryChart || !els.telemetryLegend) return;
        const topics = state.index.topics || Object.keys(TOPIC_COLORS);
        els.telemetryLegend.innerHTML = topics
          .map((tp) => {
            const color = TOPIC_COLORS[tp] || "#45e6a8";
            return `<button type="button" class="legend-pill" data-chart-topic="${escapeHtml(tp)}"><span class="legend-dot" style="background:${color};"></span>${escapeHtml(tp)}</button>`;
          })
          .join("");

        const epochs = (state.index.epochs || []).filter((ep) => ep.key !== "0");
        const rows = epochs.map((ep) => {
          const epEntries = state.index.entries.filter((e) => e.epoch_key === ep.key && e.kind !== "protocol");
          const counts = {};
          let totalMentions = 0;
          for (const tp of topics) counts[tp] = 0;
          for (const e of epEntries) {
            for (const tp of e.topics || []) {
              if (tp in counts) {
                counts[tp] += 1;
                totalMentions += 1;
              }
            }
          }
          const segs = topics
            .filter((tp) => counts[tp] > 0)
            .map((tp) => {
              const pct = totalMentions > 0 ? ((counts[tp] / totalMentions) * 100).toFixed(1) : 0;
              const color = TOPIC_COLORS[tp] || "#45e6a8";
              const tip = `${ep.label}: ${tp} - ${counts[tp]} (${pct}%)`;
              return `<span class="chart-seg" role="img" aria-label="${escapeHtml(tip)}" style="width:${pct}%;background:${color};" title="${escapeHtml(tip)}"></span>`;
            })
            .join("");
          return `
            <button type="button" class="chart-row" data-chart-epoch="${escapeHtml(ep.key)}" title="Filter archive to ${escapeHtml(ep.label)}">
              <span class="chart-label">${escapeHtml(ep.label)}</span>
              <span class="chart-bar-track">${segs}</span>
              <span class="chart-count">${epEntries.length}</span>
            </button>`;
        });
        const headerRow = `<div class="chart-header-row" aria-hidden="true"><span>Epoch</span><span>Topic Distribution</span><span>Entries</span></div>`;
        els.telemetryChart.innerHTML = headerRow + rows.join("");
      }

      function renderOnThisDay() {
        if (!state.index || !els.otdPanel || !els.otdList) return;
        const now = new Date();
        const curYear = now.getUTCFullYear();
        const monthNames = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
        const targetDayOfYear = Math.floor(
          (Date.UTC(2024, now.getUTCMonth(), now.getUTCDate()) - Date.UTC(2024, 0, 1)) / 86400000
        );

        const bestByYear = new Map();
        for (const e of state.index.entries) {
          if (e.kind !== "historical" || e.year >= curYear) continue;
          const parts = String(e.date || "").split("-").map(Number);
          if (parts.length !== 3) continue;
          const entryDoy = Math.floor(
            (Date.UTC(2024, parts[1] - 1, parts[2]) - Date.UTC(2024, 0, 1)) / 86400000
          );
          let diff = Math.abs(entryDoy - targetDayOfYear);
          diff = Math.min(diff, 366 - diff);
          if (diff <= 5) {
            const prev = bestByYear.get(e.year);
            if (!prev || diff < prev.diff) {
              bestByYear.set(e.year, { diff, entry: e });
            }
          }
        }

        const picked = Array.from(bestByYear.entries())
          .sort((a, b) => b[0] - a[0])
          .map((pair) => pair[1].entry);

        if (picked.length === 0) {
          els.otdPanel.style.display = "none";
          return;
        }

        const labelDate = `${monthNames[now.getUTCMonth()]} ${String(now.getUTCDate()).padStart(2, "0")} UTC`;
        els.otdKicker.textContent = `Near ${labelDate} (±5d) · ${picked.length}`;
        els.otdList.innerHTML = picked
          .map(
            (e) =>
              `<li><button type="button" class="otd-item-btn" data-otd-focus="${escapeHtml(e.id)}"><span class="otd-year">${escapeHtml(e.date)}</span><span class="otd-code">[${escapeHtml(e.id)}]</span><span class="otd-headline">${escapeHtml(e.title)}</span></button></li>`
          )
          .join("");
        els.otdPanel.style.display = "block";
      }

      if (els.toggleReaderPrefs && els.readerPrefsBar) {
        els.toggleReaderPrefs.addEventListener("click", () => {
          els.readerPrefsBar.classList.toggle("open");
        });
        els.readerPrefsBar.addEventListener("click", (ev) => {
          const bTheme = ev.target.closest("[data-pref-theme]");
          if (bTheme) { readerPrefs.theme = bTheme.dataset.prefTheme; applyReaderPrefs(); return; }
          const bSize = ev.target.closest("[data-pref-size]");
          if (bSize) { readerPrefs.size = bSize.dataset.prefSize; applyReaderPrefs(); return; }
          const bFont = ev.target.closest("[data-pref-font]");
          if (bFont) { readerPrefs.font = bFont.dataset.prefFont; applyReaderPrefs(); return; }
          const bScan = ev.target.closest("[data-pref-scan]");
          if (bScan) { readerPrefs.scan = bScan.dataset.prefScan; applyReaderPrefs(); return; }
        });
      }

      if (els.toggleTelemetry && els.telemetryPanel) {
        els.toggleTelemetry.addEventListener("click", () => {
          els.telemetryPanel.classList.toggle("open");
        });
      }

      if (els.closeTelemetry && els.telemetryPanel) {
        els.closeTelemetry.addEventListener("click", () => {
          els.telemetryPanel.classList.remove("open");
        });
      }

      if (els.telemetryPanel) {
        els.telemetryPanel.addEventListener("click", (ev) => {
          const epBtn = ev.target.closest("[data-chart-epoch]");
          if (epBtn) {
            state.focusEntry = "";
            state.epoch = epBtn.dataset.chartEpoch;
            state.visibleCount = PAGE_SIZE;
            render();
            window.scrollTo({ top: els.resultsSummary.getBoundingClientRect().top + window.scrollY - 24, behavior: "smooth" });
            return;
          }
          const tpBtn = ev.target.closest("[data-chart-topic]");
          if (tpBtn) {
            state.focusEntry = "";
            state.topic = state.topic === tpBtn.dataset.chartTopic ? "ALL" : tpBtn.dataset.chartTopic;
            state.visibleCount = PAGE_SIZE;
            render();
            window.scrollTo({ top: els.resultsSummary.getBoundingClientRect().top + window.scrollY - 24, behavior: "smooth" });
          }
        });
      }

      if (els.toggleOtd && els.otdList) {
        els.toggleOtd.addEventListener("click", () => {
          const collapsed = els.otdList.classList.toggle("collapsed");
          els.toggleOtd.textContent = collapsed ? "Expand" : "Collapse";
          els.toggleOtd.setAttribute("aria-expanded", String(!collapsed));
        });
      }

      const popularState = {
        activeWindow: "7d",
        data: null,
      };

      function formatCompactViews(n) {
        const num = Number(n || 0);
        if (num >= 1000000) return (num / 1000000).toFixed(1).replace(/\.0$/, "") + "M";
        if (num >= 1000) return (num / 1000).toFixed(1).replace(/\.0$/, "") + "k";
        return String(num);
      }

      function trackEntryView(entryId) {
        try {
          if (!entryId || navigator.webdriver || document.visibilityState === "prerender") return;
          if (!window.location.protocol.startsWith("http")) return;
          const sk = "d88_v_" + entryId;
          if (window.sessionStorage.getItem(sk)) return;
          window.sessionStorage.setItem(sk, "1");
          fetch("/api/views", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ id: entryId }),
            keepalive: true,
          }).catch(() => {});
        } catch (_) {}
      }

      function renderPopularViews() {
        if (!els.popularPanel || !els.popularList || !popularState.data || !state.index) return;
        const windows = popularState.data.windows || {};
        const allInfo = windows.all || { total_views: 0, items: [] };
        if (!allInfo.total_views || !(allInfo.items && allInfo.items.length)) {
          els.popularPanel.style.display = "none";
          return;
        }

        const winKey = windows[popularState.activeWindow] ? popularState.activeWindow : "all";
        const win = windows[winKey] || allInfo;
        const byId = new Map((state.index.entries || []).map((e) => [e.id, e]));

        if (els.popularTabs) {
          els.popularTabs.querySelectorAll(".pop-tab").forEach((btn) => {
            const active = btn.dataset.popWindow === winKey;
            btn.classList.toggle("active", active);
            btn.setAttribute("aria-selected", String(active));
          });
        }

        if (els.popularTotal) {
          const tot = Number(win.total_views || 0);
          els.popularTotal.textContent = `${formatCompactViews(tot)} ${tot === 1 ? "read" : "reads"}`;
        }

        const resolved = (win.items || [])
          .map((row) => ({ entry: byId.get(row.id), views: Number(row.views || 0) }))
          .filter((item) => item.entry && item.views > 0);

        if (resolved.length === 0) {
          els.popularList.innerHTML = `<li class="pop-empty">No accesses logged in this window yet.</li>`;
        } else {
          els.popularList.innerHTML = resolved
            .map(
              (item, idx) =>
                `<li><button type="button" class="pop-item-btn" data-pop-focus="${escapeHtml(item.entry.id)}">` +
                `<span class="pop-rank">#${idx + 1}</span>` +
                `<span class="pop-code">[${escapeHtml(item.entry.id)}]</span>` +
                `<span class="pop-count">${escapeHtml(formatCompactViews(item.views))} ${item.views === 1 ? "view" : "views"}</span>` +
                `<span class="pop-headline">${escapeHtml(item.entry.title)}</span>` +
                `</button></li>`
            )
            .join("");
        }

        els.popularPanel.style.display = "block";
      }

      async function loadPopularViews() {
        if (!els.popularPanel || !window.location.protocol.startsWith("http")) return;
        try {
          const resp = await fetch("/api/views", { cache: "default" });
          if (!resp.ok) return;
          const data = await resp.json();
          if (!data || !data.ok || !data.windows) return;
          popularState.data = data;
          if (!(data.windows["7d"] && data.windows["7d"].items && data.windows["7d"].items.length)) {
            popularState.activeWindow = "all";
          }
          renderPopularViews();
        } catch (_) {}
      }

      if (els.popularTabs) {
        els.popularTabs.addEventListener("click", (ev) => {
          const tab = ev.target.closest("[data-pop-window]");
          if (!tab) return;
          popularState.activeWindow = tab.dataset.popWindow;
          renderPopularViews();
        });
      }

      if (els.popularList) {
        els.popularList.addEventListener("click", (ev) => {
          const btn = ev.target.closest("[data-pop-focus]");
          if (!btn) return;
          state.focusEntry = btn.dataset.popFocus;
          trackEntryView(state.focusEntry);
          render();
          window.scrollTo({ top: els.focusBanner.getBoundingClientRect().top + window.scrollY - 24, behavior: "smooth" });
        });
      }

      if (els.otdList) {
        els.otdList.addEventListener("click", (ev) => {
          const btn = ev.target.closest("[data-otd-focus]");
          if (!btn) return;
          state.focusEntry = btn.dataset.otdFocus;
          trackEntryView(state.focusEntry);
          render();
          window.scrollTo({ top: els.focusBanner.getBoundingClientRect().top + window.scrollY - 24, behavior: "smooth" });
        });
      }

      if (els.randomEntry) {
        els.randomEntry.addEventListener("click", () => {
          if (!state.index) return;
          const pool = state.index.entries.filter((e) => e.kind !== "protocol" && e.id !== state.focusEntry);
          if (pool.length === 0) return;
          const pick = pool[Math.floor(Math.random() * pool.length)];
          state.focusEntry = pick.id;
          trackEntryView(state.focusEntry);
          render();
          window.scrollTo({ top: els.focusBanner.getBoundingClientRect().top + window.scrollY - 24, behavior: "smooth" });
        });
      }

      const subForm = document.getElementById("subscribe-form");
      const subEmail = document.getElementById("subscribe-email");
      const subHp = document.getElementById("subscribe-hp");
      const subBtn = document.getElementById("subscribe-submit");
      const subStatus = document.getElementById("subscribe-status");
      if (subForm && subEmail && subBtn && subStatus) {
        subForm.addEventListener("submit", async (ev) => {
          ev.preventDefault();
          const email = subEmail.value.trim();
          if (!email || !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email)) {
            subStatus.className = "subscribe-status err";
            subStatus.textContent = "ERROR // Please enter a valid email address.";
            return;
          }
          subBtn.disabled = true;
          subBtn.textContent = "Linking...";
          subStatus.className = "subscribe-status";
          subStatus.textContent = "Transmitting orbital relay registration...";
          try {
            const resp = await fetch("/api/subscribe", {
              method: "POST",
              headers: { "Content-Type": "application/json" },
              body: JSON.stringify({
                email,
                website: subHp ? subHp.value : "",
                source: "index",
              }),
            });
            const data = await resp.json().catch(() => ({}));
            if (resp.ok && data.ok) {
              subStatus.className = "subscribe-status ok";
              subStatus.textContent = data.message || "Uplink confirmed. Weekly transmissions queued.";
              subEmail.value = "";
            } else {
              subStatus.className = "subscribe-status err";
              subStatus.textContent = data.error || "Transmission rejected. Please try again.";
            }
          } catch (_) {
            subStatus.className = "subscribe-status err";
            subStatus.textContent = "Relay unreachable. Please try again shortly.";
          } finally {
            subBtn.disabled = false;
            subBtn.textContent = "Subscribe Free";
          }
        });
      }

      async function boot() {
        applyReaderPrefs();
        initOrbitalTelemetry();
        readUrlParams();
        try {
          const resp = await fetch("./archive-index.json", { cache: "default" });
          if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
          const data = await resp.json();
          const todayUtc = new Date().toISOString().slice(0, 10);
          const fullMonths = [
            "", "January", "February", "March", "April", "May", "June",
            "July", "August", "September", "October", "November", "December"
          ];
          let liveTodayCount = 0;
          for (const entry of data.entries || []) {
            if (entry.kind === "live" && entry.date && entry.date !== todayUtc) {
              entry.kind = "historical";
              const parts = String(entry.date).split("-");
              const yr = parts[0] || "";
              const mo = parseInt(parts[1] || "0", 10);
              entry.month_heading = (fullMonths[mo] ? `${fullMonths[mo]} ${yr}` : yr) + " // Daily Archive";
            }
            if (entry.kind === "live") liveTodayCount += 1;
            entry._haystack = buildSearchHaystack(entry);
          }
          data.live_count = liveTodayCount;
          data.archived_count = (data.entries || []).length - liveTodayCount;
          const countEl = document.getElementById("telemetry-record-counts");
          if (countEl) {
            countEl.textContent = `${data.total_entries} (${liveTodayCount} live today · ${data.archived_count} archived)`;
          }
          if (els.dateFrom && todayUtc > (els.dateFrom.max || "")) els.dateFrom.max = todayUtc;
          if (els.dateTo && todayUtc > (els.dateTo.max || "")) els.dateTo.max = todayUtc;
          state.index = data;
          populateTopics();
          renderTelemetryChart();
          renderOnThisDay();
          if (state.focusEntry) trackEntryView(state.focusEntry);
          render();
          loadPopularViews();
        } catch (err) {
          els.resultsSummary.textContent = "Live telemetry fallback active (archive-index.json unavailable over file://; serve over HTTP or Cloudflare Pages)";
          console.error("Failed to load archive-index.json:", err);
        }
      }

      boot();
    })();
  </script>
</body>
</html>
"""


def render_site(
    state: dict[str, Any],
    utc_now: datetime,
    output_path: Path,
    archive_index: dict[str, Any] | None = None,
) -> None:
    """Generate the responsive dark-mode terminal archive and full search UI at site/index.html."""
    output_path.parent.mkdir(parents=True, exist_ok=True)

    epoch = html.escape(str(state.get("current_epoch", "Unknown Epoch")))
    epoch_short = html.escape(epoch_metadata_for_year(utc_now.year)["label"])
    quarter = html.escape(str(state.get("current_quarter", "Unknown Quarter")))
    intercepts = list(reversed(state.get("recent_intercepts", [])))
    last_sync = html.escape(utc_now.strftime("%Y-%m-%d · %H:%M UTC"))

    today_iso = utc_now.strftime("%Y-%m-%d")
    total_records = archive_index["total_entries"] if archive_index else len(intercepts)
    live_count = archive_index["live_count"] if archive_index else sum(
        1 for item in intercepts if str(item.get("timestamp", ""))[:10] == today_iso
    )
    historical_count = archive_index["historical_count"] if archive_index else max(0, total_records - live_count)
    archived_count = (
        archive_index["archived_count"]
        if archive_index and "archived_count" in archive_index
        else max(0, total_records - live_count)
    )
    internal_log_count = archive_index["internal_log_count"] if archive_index else 0
    min_date = archive_index["min_date"] if archive_index else "2019-12-24"
    max_date = archive_index["max_date"] if archive_index else today_iso
    max_year = (
        archive_index["max_year"]
        if archive_index and "max_year" in archive_index
        else max(utc_now.year, int(max_date[:4]) if max_date[:4].isdigit() else utc_now.year)
    )
    archive_span = f"{min_date} → {max_date}"
    next_schedule = (
        archive_index.get("next_internal_log_schedule")
        if archive_index
        else next_weekly_synthesis_label(utc_now, state.get("last_internal_log_week"))
    )

    latest_internal = archive_index.get("latest_internal_log") if archive_index else None
    if latest_internal:
        latest_id = html.escape(str(latest_internal.get("id", "LOG")))
        latest_status_raw = str(latest_internal.get("status", "")).strip() or "Periodic Synthesis"
        latest_status = html.escape(f"Status: {latest_status_raw}")
        latest_epoch = html.escape(str(latest_internal.get("epoch_title", epoch)))
        latest_date_range = html.escape(str(latest_internal.get("date_range", "")))
        latest_title = html.escape(str(latest_internal.get("title", "Observer Internal Log")))
        latest_body_html = format_intercept_body_html(str(latest_internal.get("body", "")))
    else:
        latest_id = "PENDING"
        latest_status = "Status: Awaiting Weekly Synthesis"
        latest_epoch = epoch
        latest_date_range = html.escape(quarter)
        latest_title = "Observer Internal Log: Awaiting First Weekly Pass"
        latest_body_html = '<p class="intercept-para">No Observer Internal Log recorded yet.</p>'

    kind_labels = {
        "live": "Field Intercept · Live",
        "historical": "Field Intercept · Archive",
        "daily_digest": "Daily Planetary Digest",
        "internal_log": "Observer Internal Log",
        "protocol": "Founding Protocol",
    }
    ssr_entries = (archive_index.get("entries", []) if archive_index else [])[:8]
    cards_html: list[str] = []
    if ssr_entries:
        for entry in ssr_entries:
            eid = str(entry.get("id", ""))
            ekind = str(entry.get("kind", "historical"))
            kind_badge = kind_labels.get(ekind, "Field Intercept")
            edate = str(entry.get("date", today_iso))
            edate_range = str(entry.get("date_range", edate))
            etitle = str(entry.get("title", eid))
            eslug = entry_slug(eid)
            ctx_parts = [html.escape(str(entry.get("epoch_title", "")))]
            if entry.get("month_heading"):
                ctx_parts.append(html.escape(str(entry["month_heading"])))
            body_html = format_intercept_body_html(str(entry.get("body", "")))
            signals_html = ""
            if entry.get("signals"):
                sig_items = []
                for sig in entry["signals"]:
                    outlet = html.escape(str(sig.get("outlet", "")))
                    url = clean_signal_url(str(sig.get("url", "")))
                    if url:
                        sig_items.append(
                            f'<li><span class="sig-outlet">{outlet}</span>: '
                            f'<a href="{html.escape(url, quote=True)}" target="_blank" rel="noopener noreferrer">'
                            f"{html.escape(display_signal_url(url))}</a></li>"
                        )
                    else:
                        sig_items.append(f"<li>{outlet}</li>")
                signals_html = (
                    f'<div class="signals-block">{render_signals_heading(len(sig_items))}'
                    f'<ul class="signals-list">{"".join(sig_items)}</ul></div>'
                )
            cards_html.append(
                f"""      <article class="intercept-card kind-{html.escape(ekind)}">
        <header class="card-meta">
          <div class="meta-left">
            <span class="log-id">{html.escape(eid)}</span>
            <span class="kind-badge">{html.escape(kind_badge)}</span>
          </div>
          <time class="log-time" datetime="{html.escape(edate)}">{html.escape(edate_range)}</time>
        </header>
        <div class="card-context">{" // ".join(ctx_parts)}</div>
        <h2 class="card-title"><a href="/entry/{html.escape(eslug)}">{html.escape(etitle)}</a></h2>
        <div class="card-body">
          {body_html}{signals_html}
        </div>
      </article>"""
            )
    elif not intercepts:
        cards_html.append(
            '<article class="intercept-card empty-state">'
            "<p>NO FIELD INTERCEPTS RECORDED IN ACTIVE BUFFER. AWAITING NEXT ORBITAL PASS.</p>"
            "</article>"
        )
    else:
        for idx, item in enumerate(intercepts[:8], start=1):
            ts = str(item.get("timestamp", "UNKNOWN_TS"))
            uniform_ts = html.escape(format_utc_timestamp(ts))
            full_text = str(item.get("full_text", item.get("summary", "")))
            raw_body, _ = split_body_and_signals(full_text)
            date_iso = ts[:10] if re.match(r"^\d{4}-\d{2}-\d{2}", ts) else today_iso
            seq_label = format_88_code(date_iso, suffix=f"-{idx:02d}")
            headline, _ = extract_live_headline_and_body(raw_body, f"Field Intercept {seq_label}")
            body_html = format_intercept_body_html(full_text)
            is_today_card = date_iso == today_iso
            card_kind_cls = "kind-live" if is_today_card else "kind-historical"
            card_kind_badge = "Field Intercept · Live" if is_today_card else "Field Intercept · Archive"
            cards_html.append(
                f"""      <article class="intercept-card {card_kind_cls}">
        <header class="card-meta">
          <div class="meta-left">
            <span class="log-id">{html.escape(seq_label)}</span>
            <span class="kind-badge">{card_kind_badge}</span>
          </div>
          <time class="log-time" datetime="{html.escape(ts[:10])}">{uniform_ts}</time>
        </header>
        <h2 class="card-title">{html.escape(headline)}</h2>
        <div class="card-body">
          {body_html}
        </div>
      </article>"""
            )

    document = (
        SITE_HTML_TEMPLATE.replace("{{CURRENT_EPOCH}}", epoch)
        .replace("{{CURRENT_EPOCH_SHORT}}", epoch_short)
        .replace("{{CURRENT_QUARTER}}", quarter)
        .replace("{{ARCHIVE_SPAN}}", html.escape(archive_span))
        .replace("{{TOTAL_RECORDS}}", str(total_records))
        .replace("{{LIVE_COUNT}}", str(live_count))
        .replace("{{HISTORICAL_COUNT}}", str(historical_count))
        .replace("{{ARCHIVED_COUNT}}", str(archived_count))
        .replace("{{INTERNAL_LOG_COUNT}}", str(internal_log_count))
        .replace("{{LAST_SYNC}}", last_sync)
        .replace("{{MIN_DATE}}", html.escape(min_date))
        .replace("{{MAX_DATE}}", html.escape(max_date))
        .replace("{{MAX_YEAR}}", str(max_year))
        .replace("{{LATEST_INTERNAL_ID}}", latest_id)
        .replace("{{LATEST_INTERNAL_STATUS}}", latest_status)
        .replace("{{LATEST_INTERNAL_EPOCH}}", latest_epoch)
        .replace("{{LATEST_INTERNAL_DATE_RANGE}}", latest_date_range)
        .replace("{{LATEST_INTERNAL_TITLE}}", latest_title)
        .replace("{{LATEST_INTERNAL_BODY_HTML}}", latest_body_html)
        .replace("{{NEXT_INTERNAL_SCHEDULE}}", html.escape(str(next_schedule)))
        .replace("{{FALLBACK_CARDS}}", "\n".join(cards_html))
    )
    output_path.write_text(document, encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Directive 88-Alpha Exo-Observer Agent & Archive Builder")
    parser.add_argument(
        "--render-only",
        action="store_true",
        help="Rebuild site/archive-index.json and site/index.html from existing logs without calling Gemini.",
    )
    parser.add_argument(
        "--internal-log",
        action="store_true",
        help="Force-generate a weekly Observer Internal Log synthesis after harvesting the field intercept.",
    )
    parser.add_argument(
        "--internal-log-only",
        action="store_true",
        help="Only generate a weekly Observer Internal Log from existing intercepts and rebuild the site.",
    )
    parser.add_argument(
        "--daily-digest",
        action="store_true",
        help="Force-generate a Daily Planetary Digest after harvesting the field intercept.",
    )
    parser.add_argument(
        "--daily-digest-only",
        action="store_true",
        help="Only generate a Daily Planetary Digest from existing intercepts and rebuild the site.",
    )
    args = parser.parse_args(argv)

    load_local_env(ENV_PATH)

    state = load_state(STATE_PATH)
    utc_now = datetime.now(timezone.utc)
    if sync_temporal_state(state, utc_now):
        print(
            f"[INFO] Synchronised temporal state: {state['current_epoch']} "
            f"({state['current_quarter']})."
        )
        if not args.render_only:
            save_state(STATE_PATH, state)
    protocol: str | None = None

    if not args.render_only and not args.internal_log_only and not args.daily_digest_only:
        protocol = load_protocol(PROTOCOL_PATH)

        print(f"[INFO] Harvesting global telemetry signals from {len(FEEDS)} feeds...")
        signals = fetch_signals()
        if not signals:
            print("[ERROR] No telemetry signals could be retrieved from any feed.", file=sys.stderr)
            return 1
        print(f"[INFO] Collected {len(signals)} signals across active feeds.")

        prompt = build_prompt(signals, state, utc_now)
        intercept_text, model_used = generate_intercept(protocol, prompt, enforce_single_story=True)
        skip_reason = parse_skip_response(intercept_text)
        if skip_reason:
            print(f"[INFO] Novelty gate triggered via {model_used}: skipped intercept ({skip_reason})")
        else:
            print(f"[INFO] Field intercept generated via {model_used}.")

            log_path = append_markdown_log(LOGS_DIR, utc_now, state, intercept_text, model_used)
            print(f"[INFO] Appended dossier log: {log_path.relative_to(BASE_DIR)}")

            record = {
                "timestamp": utc_now.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "summary": extract_summary(intercept_text),
                "full_text": intercept_text,
            }
            state["recent_intercepts"].append(record)
            state["recent_intercepts"] = state["recent_intercepts"][-MAX_RECENT_INTERCEPTS:]
            _, cited_signals = split_body_and_signals(intercept_text)
            for sig in cited_signals:
                url = sig.get("url", "").strip()
                if url and url not in state["recent_urls"]:
                    state["recent_urls"].append(url)
            state["recent_urls"] = state["recent_urls"][-MAX_RECENT_URLS:]
            save_state(STATE_PATH, state)
            print(
                f"[INFO] Updated state.json ({len(state['recent_intercepts'])} buffered intercepts, "
                f"{len(state['recent_urls'])} tracked URLs)."
            )

    if not args.render_only:
        live_intercepts = load_all_live_intercepts(
            LOGS_DIR,
            state,
            current_date_iso=utc_now.strftime("%Y-%m-%d"),
        )

        # Daily Planetary Digest (auto at >=22:00 UTC with >=3 intercepts, or forced)
        force_digest = args.daily_digest or args.daily_digest_only
        target_digest_date = determine_daily_digest_target_date(
            state,
            utc_now,
            live_intercepts,
            DIGESTS_DIR,
            force=force_digest,
        )
        if target_digest_date:
            if protocol is None:
                protocol = load_protocol(PROTOCOL_PATH)
            day_items = [e for e in live_intercepts if e["date"] == target_digest_date]
            if day_items:
                print(
                    f"[INFO] Synthesising Daily Planetary Digest for {target_digest_date} "
                    f"from {len(day_items)} intercepts..."
                )
                recent_digests = [
                    d["title"]
                    for d in load_all_daily_digests(DIGESTS_DIR, state)
                    if d.get("date") != target_digest_date and d.get("title")
                ]
                dg_prompt = build_daily_digest_prompt(
                    target_digest_date,
                    day_items,
                    state,
                    utc_now,
                    recent_digest_titles=recent_digests,
                )
                raw_dg, dg_model = generate_intercept(protocol, dg_prompt)
                dg_headline, dg_body = extract_live_headline_and_body(
                    raw_dg,
                    f"Daily Planetary Digest: {target_digest_date}",
                )
                dg_path = write_daily_digest_markdown(
                    DIGESTS_DIR,
                    target_digest_date,
                    utc_now,
                    state,
                    dg_headline,
                    dg_body,
                    dg_model,
                    len(day_items),
                )
                state["last_daily_digest_date"] = target_digest_date
                save_state(STATE_PATH, state)
                print(f"[INFO] Wrote Daily Planetary Digest: {dg_path.relative_to(BASE_DIR)}")
        elif force_digest:
            print("[WARN] No intercepts available to synthesise a Daily Planetary Digest.", file=sys.stderr)

        force_internal = args.internal_log or args.internal_log_only
        target_week = determine_internal_log_target_week(
            state,
            utc_now,
            live_intercepts,
            INTERNAL_LOGS_DIR,
            force=force_internal,
        )
        if target_week:
            if protocol is None:
                protocol = load_protocol(PROTOCOL_PATH)
            week_intercepts = intercepts_for_iso_week(live_intercepts, target_week)
            if not week_intercepts:
                week_intercepts = live_intercepts[-15:]

            hist_entries, _ = load_historical_archive(HISTORICAL_DIR)
            existing_internal = sorted(
                [e for e in hist_entries if e["kind"] == "internal_log"]
                + load_all_live_internal_logs(INTERNAL_LOGS_DIR, state),
                key=lambda e: e["sort_key"],
            )
            previous_log = existing_internal[-1] if existing_internal else None

            print(
                f"[INFO] Synthesising Observer Internal Log for {target_week} "
                f"from {len(week_intercepts)} intercepts..."
            )
            il_prompt = build_internal_log_prompt(
                target_week,
                week_intercepts,
                previous_log,
                state,
                utc_now,
            )
            raw_il, il_model = generate_intercept(protocol, il_prompt)
            il_status, il_body = parse_internal_log_response(raw_il)
            il_path = write_internal_log_markdown(
                INTERNAL_LOGS_DIR,
                target_week,
                utc_now,
                state,
                il_status,
                il_body,
                il_model,
                len(week_intercepts),
            )
            state["last_internal_log_week"] = target_week
            save_state(STATE_PATH, state)
            print(f"[INFO] Wrote Observer Internal Log ({il_status}): {il_path.relative_to(BASE_DIR)}")
        elif force_internal:
            print("[WARN] No live intercepts available to synthesise an Observer Internal Log.", file=sys.stderr)

    archive_index = build_archive_index(
        state,
        utc_now,
        LOGS_DIR,
        INTERNAL_LOGS_DIR,
        HISTORICAL_DIR,
        ARCHIVE_INDEX_PATH,
    )
    print(
        f"[INFO] Generated unified archive index: {ARCHIVE_INDEX_PATH.relative_to(BASE_DIR)} "
        f"({archive_index['total_entries']} entries: {archive_index['live_count']} live today, "
        f"{archive_index['historical_count']} archived intercepts, "
        f"{archive_index['internal_log_count']} internal logs)."
    )

    entry_pages_count = render_entry_pages(archive_index, ENTRY_DIR)
    print(f"[INFO] Generated {entry_pages_count} static entry SEO pages in {ENTRY_DIR.relative_to(BASE_DIR)}/")

    directorate_index = build_directorate_index(DIRECTORATE_DIR, utc_now, DIRECTORATE_INDEX_PATH)
    print(
        f"[INFO] Generated Directorate index: {DIRECTORATE_INDEX_PATH.relative_to(BASE_DIR)} "
        f"({directorate_index['total_briefings']} briefings)."
    )
    render_directorate_page(directorate_index, archive_index, DIRECTORATE_PAGE_PATH)
    print(f"[INFO] Generated Directorate page: {DIRECTORATE_PAGE_PATH.relative_to(BASE_DIR)}")

    dir_pages_count = render_directorate_pages(directorate_index, archive_index, DIRECTORATE_PAGES_DIR)
    print(
        f"[INFO] Generated {dir_pages_count} static Directorate SEO pages in "
        f"{DIRECTORATE_PAGES_DIR.relative_to(BASE_DIR)}/"
    )

    build_rss_feed(archive_index, FEED_PATH, directorate_index=directorate_index)
    print(f"[INFO] Generated RSS feed: {FEED_PATH.relative_to(BASE_DIR)}")

    render_rss_page(archive_index, RSS_PAGE_PATH, directorate_index=directorate_index)
    print(f"[INFO] Generated styled RSS page: {RSS_PAGE_PATH.relative_to(BASE_DIR)}")

    build_seo_files(archive_index, SITEMAP_PATH, ROBOTS_PATH, directorate_index=directorate_index)
    print(f"[INFO] Generated SEO files: {SITEMAP_PATH.relative_to(BASE_DIR)}, {ROBOTS_PATH.relative_to(BASE_DIR)}")

    active_entry_ids = {str(e["id"]) for e in archive_index.get("entries", [])}
    render_platform_files(NOT_FOUND_PATH, HEADERS_PATH, REDIRECTS_PATH, active_ids=active_entry_ids)
    print(
        f"[INFO] Generated platform files: {NOT_FOUND_PATH.relative_to(BASE_DIR)}, "
        f"{HEADERS_PATH.relative_to(BASE_DIR)}, {REDIRECTS_PATH.relative_to(BASE_DIR)}"
    )

    render_site(state, utc_now, INDEX_PATH, archive_index=archive_index)
    print(f"[INFO] Generated static archive page: {INDEX_PATH.relative_to(BASE_DIR)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
