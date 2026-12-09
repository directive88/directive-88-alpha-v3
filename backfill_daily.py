#!/usr/bin/env python3
"""Directive 88-Alpha: Daily Historical Archive Backfill Engine.

Populates daily world-news entries (2019-12-24 to present) into
src/content/historical/daily/<YYYY>.json using verified day-by-day events
from Wikipedia's Portal:Current_events archive and Gemini synthesis in the
exact Directive 88-Alpha two-paragraph Fact + [Inference] protocol with
canonical 88.(epoch).(week 01-52).(day 1-7) IDs.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import agent

DAILY_DIR = agent.HISTORICAL_DIR / "daily"
WIKI_API = "https://en.wikipedia.org/w/api.php"
WIKI_USER_AGENT = "Directive-88-Alpha-Backfill/1.0 (+https://directive-88-alpha-v3.pages.dev)"

MONTH_NAMES = [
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
]


def existing_archive_dates() -> set[str]:
    """Return all ISO dates already covered across historical and daily JSON files."""
    covered: set[str] = set()
    for p in sorted(agent.HISTORICAL_DIR.glob("*.json")):
        data = json.loads(p.read_text(encoding="utf-8"))
        for e in data.get("entries", []):
            if e.get("kind") == "historical" and e.get("date"):
                covered.add(str(e["date"]))
    if DAILY_DIR.is_dir():
        for p in sorted(DAILY_DIR.glob("*.json")):
            data = json.loads(p.read_text(encoding="utf-8"))
            for e in data.get("entries", []):
                if e.get("date"):
                    covered.add(str(e["date"]))
    return covered


def fetch_wikipedia_day_events(target: date) -> str:
    """Fetch plain-text global current events for a specific date from Wikipedia Portal:Current_events."""
    page_title = f"Portal:Current_events/{target.year}_{MONTH_NAMES[target.month]}_{target.day}"
    params = urllib.parse.urlencode(
        {
            "action": "query",
            "prop": "extracts",
            "explaintext": "1",
            "titles": page_title,
            "format": "json",
            "redirects": "1",
        }
    )
    req = urllib.request.Request(f"{WIKI_API}?{params}", headers={"User-Agent": WIKI_USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError) as exc:
        print(f"[WARN] Wikipedia fetch failed for {target.isoformat()}: {exc}", file=sys.stderr)
        return ""

    pages = payload.get("query", {}).get("pages", {})
    for page in pages.values():
        extract = str(page.get("extract", "")).strip()
        if extract and len(extract) > 80:
            return extract[:6000]
    return ""


def build_daily_backfill_prompt(target: date, entry_id: str, raw_events: str) -> str:
    """Build the Gemini prompt to turn a single historical day's verified events into a uniform post."""
    iso_str = target.isoformat()
    epoch_roman = agent.to_roman_epoch(target.year)
    return f"""Historical Date Context:
- Earth Date: {iso_str}
- Orbital Entry Coordinate: {entry_id}
- Epoch: Epoch {epoch_roman} (Earth Cycle {target.year})

Verified World Events Logged on {iso_str} (from Wikipedia Portal:Current_events):
{raw_events}

Task Instructions:
1. Select the 1 to 2 most significant WORLD NEWS developments from {iso_str} above (geopolitics, macroeconomics, science/space, climate/energy, technology/AI, or major public health). Exclude minor local crime, celebrity gossip, sports trivia, or routine domestic items without international relevance.
2. Output Line 1 as `Headline: <concise 8-14 word objective world-news headline>`.
3. Leave one blank line, then write strictly between 100 and 155 words across exactly two short paragraphs:
   - Paragraph 1: State the verified empirical facts objectively and concisely in the clinical Exo-Observer voice, grounded strictly in the events above.
   - Paragraph 2: Provide a causal likelihood / civilisational analysis weighing structural, economic, or strategic incentives. EVERY sentence in Paragraph 2 MUST begin with `[Inference] `.
4. Plain text only (no markdown headings, no bolding, no bullet lists, no code fences, no emojis, no em-dashes or en-dashes). Strictly Australian English.
"""


def load_daily_year_file(year: int) -> dict[str, Any]:
    path = DAILY_DIR / f"{year}.json"
    if path.is_file():
        return json.loads(path.read_text(encoding="utf-8"))
    return {"year": year, "entries": []}


def save_daily_year_file(year: int, payload: dict[str, Any]) -> Path:
    DAILY_DIR.mkdir(parents=True, exist_ok=True)
    payload["entries"] = sorted(payload["entries"], key=lambda e: e["date"])
    path = DAILY_DIR / f"{year}.json"
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Backfill daily historical Directive 88-Alpha entries")
    parser.add_argument("--start", required=True, help="Start date inclusive (YYYY-MM-DD), e.g. 2020-01-01")
    parser.add_argument("--end", required=True, help="End date inclusive (YYYY-MM-DD), e.g. 2020-01-31")
    parser.add_argument("--max-days", type=int, default=31, help="Maximum new days to backfill in one run")
    parser.add_argument("--sleep", type=float, default=1.0, help="Seconds to sleep between API calls")
    args = parser.parse_args(argv)

    agent.load_local_env(agent.ENV_PATH)
    protocol = agent.load_protocol(agent.PROTOCOL_PATH)

    start_d = date.fromisoformat(args.start)
    end_d = date.fromisoformat(args.end)
    if end_d < start_d:
        print("[ERROR] --end must be on or after --start.", file=sys.stderr)
        return 1

    covered = existing_archive_dates()
    year_cache: dict[int, dict[str, Any]] = {}
    generated = 0
    cur = start_d

    while cur <= end_d and generated < args.max_days:
        iso_str = cur.isoformat()
        if iso_str in covered:
            cur += timedelta(days=1)
            continue

        raw_events = fetch_wikipedia_day_events(cur)
        if not raw_events:
            print(f"[SKIP] {iso_str}: No Wikipedia Current Events text available.")
            cur += timedelta(days=1)
            continue

        entry_id = agent.format_88_code(iso_str)
        prompt = build_daily_backfill_prompt(cur, entry_id, raw_events)
        try:
            raw_text, model_used = agent.generate_intercept(protocol, prompt)
        except Exception as exc:
            print(f"[ERROR] Gemini failed for {iso_str}: {exc}", file=sys.stderr)
            break

        headline, body_clean = agent.extract_live_headline_and_body(raw_text, f"Planetary Log {entry_id}")
        page_slug = f"Portal:Current_events/{cur.year}_{MONTH_NAMES[cur.month]}_{cur.day}"
        entry = {
            "id": entry_id,
            "kind": "historical",
            "date": iso_str,
            "date_range": iso_str,
            "month_heading": f"{MONTH_NAMES[cur.month]} {cur.year} // Daily Archive",
            "title": headline,
            "body": body_clean,
            "signals": [
                {
                    "outlet": "Wikipedia Current Events Archive",
                    "url": f"https://en.wikipedia.org/wiki/{page_slug}",
                }
            ],
        }

        if cur.year not in year_cache:
            year_cache[cur.year] = load_daily_year_file(cur.year)
        year_cache[cur.year]["entries"].append(entry)
        save_daily_year_file(cur.year, year_cache[cur.year])
        covered.add(iso_str)
        generated += 1
        print(f"[OK] {entry_id} ({iso_str}) via {model_used}: {headline}")

        cur += timedelta(days=1)
        if args.sleep > 0:
            time.sleep(args.sleep)

    print(f"[INFO] Backfilled {generated} new daily historical entries.")
    if generated > 0:
        state = agent.load_state(agent.STATE_PATH)
        utc_now = datetime.now(timezone.utc)
        idx = agent.build_archive_index(
            state,
            utc_now,
            agent.LOGS_DIR,
            agent.INTERNAL_LOGS_DIR,
            agent.HISTORICAL_DIR,
            agent.ARCHIVE_INDEX_PATH,
        )
        agent.build_rss_feed(idx, agent.FEED_PATH)
        agent.render_site(state, utc_now, agent.INDEX_PATH, archive_index=idx)
        print(f"[INFO] Rebuilt site and archive index ({idx['total_entries']} total entries).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
