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
# Synthesis passes chain gemini-helium -> gemini-4-hydrogen -> gemini-3.8-flash (no silent Flash-Lite fallback).
PRIMARY_MODEL = os.environ.get("GEMINI_PRIMARY_MODEL", "gemini-helium")
FALLBACK_MODEL = os.environ.get("GEMINI_FALLBACK_MODEL", "gemini-4-hydrogen")
SECONDARY_FALLBACK_MODEL = os.environ.get("GEMINI_SECONDARY_FALLBACK_MODEL", "gemini-3.8-flash")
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
        (SECONDARY_FALLBACK_MODEL, 3, 8),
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



# Bind modular static site renderer (stdlib-only) while re-exporting symbols on agent.
from site_builder import (  # noqa: E402
    DIRECTORATE_PAGE_TEMPLATE,
    ENTRY_PAGE_TEMPLATE,
    RSS_PAGE_TEMPLATE,
    SITE_HTML_TEMPLATE,
    build_directorate_index,
    build_rss_feed,
    build_seo_files,
    configure_helpers as _configure_site_builder,
    directorate_permalink_url,
    entry_permalink_url,
    entry_slug,
    generate_og_cards,
    load_all_directorate_briefings,
    render_directorate_page,
    render_directorate_pages,
    render_entry_pages,
    render_platform_files,
    render_rss_page,
    render_site,
)

_configure_site_builder(
    SITE_URL=SITE_URL,
    LEGACY_REDIRECTS_PATH=LEGACY_REDIRECTS_PATH,
    clean_signal_url=clean_signal_url,
    display_signal_url=display_signal_url,
    epoch_metadata_for_year=epoch_metadata_for_year,
    extract_live_headline_and_body=extract_live_headline_and_body,
    format_88_code=format_88_code,
    format_intercept_body_html=format_intercept_body_html,
    format_utc_timestamp=format_utc_timestamp,
    next_weekly_synthesis_label=next_weekly_synthesis_label,
    render_signals_heading=render_signals_heading,
    split_body_and_signals=split_body_and_signals,
)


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

    directorate_index = build_directorate_index(DIRECTORATE_DIR, utc_now, DIRECTORATE_INDEX_PATH)
    print(
        f"[INFO] Generated Directorate index: {DIRECTORATE_INDEX_PATH.relative_to(BASE_DIR)} "
        f"({directorate_index['total_briefings']} briefings)."
    )

    og_entry_slugs, og_dir_slugs = generate_og_cards(
        archive_index,
        directorate_index,
        SITE_DIR / "og",
        entry_slug,
    )
    print(
        f"[INFO] Generated Open Graph PNG cards in site/og/ "
        f"({len(og_entry_slugs)} entries, {len(og_dir_slugs)} Directorate dossiers)."
    )

    entry_pages_count = render_entry_pages(archive_index, ENTRY_DIR, og_entry_slugs=og_entry_slugs)
    print(f"[INFO] Generated {entry_pages_count} static entry SEO pages in {ENTRY_DIR.relative_to(BASE_DIR)}/")

    render_directorate_page(directorate_index, archive_index, DIRECTORATE_PAGE_PATH)
    print(f"[INFO] Generated Directorate page: {DIRECTORATE_PAGE_PATH.relative_to(BASE_DIR)}")

    dir_pages_count = render_directorate_pages(
        directorate_index,
        archive_index,
        DIRECTORATE_PAGES_DIR,
        og_dir_slugs=og_dir_slugs,
    )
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

    render_site(
        state,
        utc_now,
        INDEX_PATH,
        archive_index=archive_index,
        directorate_index=directorate_index,
    )
    print(f"[INFO] Generated static archive page: {INDEX_PATH.relative_to(BASE_DIR)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
