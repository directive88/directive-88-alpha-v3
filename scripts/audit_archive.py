#!/usr/bin/env python3
"""Deterministic quality, provenance, and link-integrity auditor for Directive 88-Alpha archives."""

from __future__ import annotations

import argparse
import concurrent.futures
import datetime
import json
import re
import ssl
import sys
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parent.parent
HISTORICAL_DIR = BASE_DIR / "src" / "content" / "historical"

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

TAXONOMY_TERMS: list[tuple[str, re.Pattern[str]]] = [
    ("Primary Shell", re.compile(r"\bprimary shells?\b", re.IGNORECASE)),
    ("Synthetic Mirror", re.compile(r"\bsynthetic mirrors?\b", re.IGNORECASE)),
    ("Kinetic Stall", re.compile(r"\bkinetic stalls?\b", re.IGNORECASE)),
    ("Global Nervous System", re.compile(r"\bglobal nervous system\b", re.IGNORECASE)),
    ("Agentic Delegate", re.compile(r"\bagentic delegates?\b", re.IGNORECASE)),
    ("Hardened Hive", re.compile(r"\bhardened hives?\b", re.IGNORECASE)),
]
KINETIC_RE = re.compile(r"\bkinetic\b", re.IGNORECASE)

PROPER_NOUN_ALLOWLIST = re.compile(
    r"(?:"
    r"World Health Organization|World Meteorological Organization|World Trade Organization|"
    r"North Atlantic Treaty Organization|Organization of American States|"
    r"Organization for Security and Co-?operation|Organization of the Petroleum Exporting Countries|"
    r"International Labour Organization|International Organization for Migration|"
    r"Food and Agriculture Organization|Shanghai Cooperation Organization|"
    r"Centers for Disease Control|Center for Strategic|Center for [A-Z][a-zA-Z]+|"
    r"Kennedy Center|Lincoln Center|World Trade Center|Johnson Space Center|"
    r"Goddard Space Flight Center|National Hurricane Center|National Cyber|"
    r"Department of Defense|Defense Department|Secretary of Defense|National Defense|"
    r"Defense Production Act|Australian Labor Party|Department of Labor|"
    r"Bureau of Labor Statistics|Labor Day"
    r")"
)

US_SPELLING_RE = re.compile(
    r"\b("
    r"analyz\w+|behavior\w*|civilization\w*|prioritiz\w+|synthesiz\w+|"
    r"center(?:ed|ing|s)?|defenses?|organization\w*|globalization|"
    r"stabiliz\w+|utiliz\w+|moderniz\w+|characteriz\w+|polariz\w+|"
    r"weaponiz\w+|mobiliz\w+|subsidiz\w+|monetiz\w+|authoriz\w+|"
    r"categoriz\w+|normaliz\w+|digitiz\w+|standardiz\w+|marginaliz\w+|"
    r"realized?|realizing|recognized?|recognizing|"
    r"favor(?:ed|ing|s|able)?|labors?|labored|laboring|"
    r"neighbor(?:s|ed|ing|hood)?|colors?|colored|coloring"
    r")\b",
    re.IGNORECASE,
)

DASH_RE = re.compile(r"[—–]")
EMOJI_RE = re.compile(r"[\U0001F300-\U0001FAFF\u2600-\u27BF]")

CARICATURE_RE = re.compile(
    r"(?:"
    r"\b(?:the\s+)?[A-Z][a-zA-Z-]{1,20}\s+node\b|"
    r"\bbipeds?\b|"
    r'"[A-Za-z0-9 -]{2,30}"\s+(?:hive|unit)\b|'
    r"\bthe\s+Cave\b|"
    r"\bDigital\s+Cave\b|"
    r"\bSilence\s+Protocol\b"
    r")"
)

BOILERPLATE_RE = re.compile(
    r"(?:"
    r"the highest[- ]likelihood explanation|"
    r"the most probable explanation|"
    r"protracted institutional friction|"
    r"systemic exposure|"
    r"cascading disruption|"
    r"weighs competing strategic incentives|"
    r"highlights ongoing friction"
    r")",
    re.IGNORECASE,
)

TRACKING_PARAMS = {
    "utm_source",
    "utm_medium",
    "utm_campaign",
    "utm_term",
    "utm_content",
    "fbclid",
    "gclid",
    "mc_cid",
    "mc_eid",
    "cmpid",
    "ocid",
    "ref",
}

GENERIC_HUB_PATHS = {
    "",
    "/",
    "/home",
    "/home/",
    "/index.html",
    "/index.htm",
    "/news",
    "/news/",
    "/world",
    "/world/",
    "/en",
    "/en/",
}

OUTLET_ALIASES: dict[str, list[str]] = {
    "associated press": ["ap", "ap news", "associated press"],
    "ap news": ["ap", "ap news", "associated press"],
    "ap": ["ap", "ap news", "associated press"],
    "bbc news": ["bbc", "bbc news", "bbc world"],
    "bbc world": ["bbc", "bbc news", "bbc world"],
    "al jazeera english": ["al jazeera", "al jazeera english"],
    "al jazeera": ["al jazeera", "al jazeera english"],
    "the guardian": ["guardian", "the guardian"],
    "deutsche welle": ["dw", "deutsche welle"],
    "dw": ["dw", "deutsche welle"],
    "france 24": ["france 24", "france24"],
    "south china morning post": ["scmp", "south china morning post"],
    "channel newsasia": ["cna", "channel newsasia"],
    "cna": ["cna", "channel newsasia"],
    "world meteorological organization": ["wmo", "world meteorological organization"],
    "world health organization": ["who", "world health organization"],
    "united nations": ["un", "u.n.", "united nations", "un news"],
    "un news": ["un", "u.n.", "united nations", "un news"],
    "un desa": ["un desa", "united nations"],
    "international monetary fund": ["imf", "international monetary fund"],
    "imf elibrary": ["imf", "international monetary fund"],
    "nasa": ["nasa"],
    "european commission": ["european commission", "eu"],
    "european parliament": ["european parliament", "eu"],
    "european court of auditors": ["european court of auditors", "eca"],
    "european centre for disease prevention and control": ["ecdc", "european centre for disease prevention"],
    "council on foreign relations": ["cfr", "council on foreign relations"],
    "copernicus climate change service": ["copernicus", "c3s"],
    "us department of state": ["state department", "us department of state"],
    "the white house": ["white house"],
    "uk parliament house of commons library": ["house of commons library", "uk parliament"],
    "house of commons library": ["house of commons library", "uk parliament"],
    "npr": ["npr", "national public radio"],
    "pbs newshour": ["pbs", "pbs newshour"],
    "reuters": ["reuters"],
    "financial times": ["ft", "financial times"],
    "the new york times": ["new york times", "nytimes"],
    "japan times": ["japan times"],
    "the hindu": ["the hindu"],
    "africanews": ["africanews"],
    "carbon brief": ["carbon brief"],
    "acled": ["acled"],
    "ifes": ["ifes", "international foundation for electoral systems"],
    "international energy agency": ["iea", "international energy agency"],
    "global carbon project": ["global carbon project"],
}


def to_roman_epoch(year: int) -> str:
    num = year - 2019
    if num <= 0:
        return "0"
    vals = [(100, "C"), (90, "XC"), (50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]
    out: list[str] = []
    for v, sym in vals:
        while num >= v:
            out.append(sym)
            num -= v
    return "".join(out)


def format_88_code(iso_date: str, suffix: str = "") -> str:
    d = datetime.date.fromisoformat(iso_date)
    epoch = to_roman_epoch(d.year)
    week = min(max(((d - datetime.date(d.year, 1, 1)).days // 7) + 1, 1), 52)
    day = d.isoweekday()
    base = f"88.{epoch}.{week:02d}.{day}"
    return f"{base}{suffix}" if suffix else base


def base_domain(url: str) -> str:
    host = urllib.parse.urlparse(url).netloc.lower().split(":", 1)[0]
    for prefix in ("www.", "news.", "science.", "climate.", "afro.", "wwwnc.", "data.", "elibrary."):
        if host.startswith(prefix):
            host = host[len(prefix) :]
    # Collapse common institutional subdomains to one organisation domain
    parts = host.split(".")
    if len(parts) >= 3:
        two_part_tlds = {"co.uk", "org.uk", "ac.uk", "gov.uk", "com.au", "gov.au", "org.au", "gc.ca"}
        tail2 = ".".join(parts[-2:])
        if tail2 in two_part_tlds:
            return ".".join(parts[-3:])
        return tail2
    return host


def detect_merged_story_in_entry(title: str, p1: str) -> str | None:
    if re.search(
        r"(?i)\b(?:separately,|simultaneously,|concurrently,|in separate developments|in another development|meanwhile,\s+(?:in|according|reports|[A-Z])|elsewhere,)",
        p1,
    ):
        return "Paragraph 1 contains multi-story transition marker"

    if re.search(r"(?i)\bwhile\s+(?!\w+ing\b)[A-Za-z][A-Za-z0-9'-]*(?:\s+[A-Za-z0-9'-]+){2,}", title):
        return f"Headline splices two clauses with 'while': {title}"

    as_match = re.search(r"(?i)^(.+?)\s+as\s+(.+)$", title)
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
            return f"Headline splices two events with 'as': {title}"

    return None


def outlet_mentioned_in_p1(outlet: str, p1: str) -> bool:
    p1_low = p1.lower()
    cleaned = re.sub(r"\s*\([^)]*\)\s*", "", outlet).strip().lower()
    if not cleaned:
        return False
    candidates = [cleaned]
    if cleaned in OUTLET_ALIASES:
        candidates.extend(OUTLET_ALIASES[cleaned])
    # Also match stripping leading 'the '
    if cleaned.startswith("the "):
        candidates.append(cleaned[4:])
    return any(re.search(rf"(?<!\w){re.escape(c)}(?!\w)", p1_low) for c in candidates if len(c) >= 2)


def count_taxonomy_terms(text: str) -> list[str]:
    found: list[str] = []
    for label, pat in TAXONOMY_TERMS:
        if pat.search(text):
            found.append(label)
    # Count 'Kinetic' only outside 'Kinetic Stall'
    without_stall = TAXONOMY_TERMS[2][1].sub("", text)
    if KINETIC_RE.search(without_stall):
        found.append("Kinetic")
    return found


def check_us_spellings(text: str) -> list[str]:
    stripped = PROPER_NOUN_ALLOWLIST.sub(" ", text)
    return [m.lower() for m in US_SPELLING_RE.findall(stripped)]


def audit_files(paths: list[Path]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    errors: list[dict[str, Any]] = []
    seen_ids: dict[str, str] = {}
    seen_urls: dict[str, str] = {}
    per_file_stats: dict[str, Any] = {}
    all_urls: list[tuple[str, str, str]] = []

    def add_err(fn: str, eid: str, code: str, msg: str) -> None:
        errors.append({"file": fn, "id": eid, "code": code, "message": msg})

    for path in paths:
        fn = path.name
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except Exception as exc:
            add_err(fn, "-", "invalid_json", str(exc))
            continue

        entries = data.get("entries")
        if not isinstance(entries, list):
            add_err(fn, "-", "missing_entries", "Top-level 'entries' list missing")
            continue

        epoch_ids = {str(item.get("id", "")).strip() for item in entries}
        epoch_domain_counts: Counter[str] = Counter()
        epoch_sig_total = 0
        hist_count = 0
        int_count = 0
        prev_date = ""

        for item in entries:
            eid = str(item.get("id", "")).strip()
            kind = str(item.get("kind", "historical")).strip()
            date_str = str(item.get("date", "")).strip()
            title = str(item.get("title", "")).strip()
            body = str(item.get("body", "")).strip()
            month_heading = str(item.get("month_heading", "")).strip()
            status = str(item.get("status", "")).strip()
            signals = item.get("signals") or []

            if not eid:
                add_err(fn, "(missing)", "missing_id", "Entry missing id")
                continue
            if eid in seen_ids:
                add_err(fn, eid, "duplicate_id", f"Duplicate id already in {seen_ids[eid]}")
            else:
                seen_ids[eid] = fn

            # Date & chronological check
            if not re.match(r"^\d{4}-\d{2}-\d{2}$", date_str):
                add_err(fn, eid, "invalid_date", f"Invalid ISO date: {date_str!r}")
            else:
                try:
                    datetime.date.fromisoformat(date_str)
                except ValueError as exc:
                    add_err(fn, eid, "invalid_date", f"Bad calendar date {date_str}: {exc}")
                if prev_date and date_str < prev_date:
                    add_err(fn, eid, "unsorted_date", f"Date {date_str} precedes previous entry date {prev_date}")
                prev_date = date_str

            # Coordinate formula check
            if kind == "historical":
                hist_count += 1
                if re.match(r"^\d{4}-\d{2}-\d{2}$", date_str):
                    expected_base = format_88_code(date_str)
                    if not re.match(rf"^{re.escape(expected_base)}(?:-\d{{2}})?$", eid):
                        add_err(fn, eid, "coordinate_mismatch", f"Expected {expected_base}(-#) for date {date_str}")
            elif kind == "internal_log":
                int_count += 1
                if re.match(r"^\d{4}-\d{2}-\d{2}$", date_str):
                    expected_int = format_88_code(date_str, suffix="-INT")
                    if eid != expected_int:
                        add_err(fn, eid, "coordinate_mismatch", f"Expected {expected_int} for date {date_str}")
            elif kind == "protocol":
                if not re.match(r"^88\.0\.52\.2-\d{2}$", eid):
                    add_err(fn, eid, "coordinate_mismatch", f"Unexpected protocol coordinate {eid}")

            # Month heading consistency
            if kind == "historical" and month_heading and re.match(r"^\d{4}-\d{2}-\d{2}$", date_str):
                m_idx = int(date_str[5:7])
                expected_m = MONTH_NAMES[m_idx] if 1 <= m_idx <= 12 else ""
                hm = re.match(r"^([A-Za-z]+):", month_heading)
                if hm and expected_m and hm.group(1) != expected_m:
                    add_err(fn, eid, "month_heading_mismatch", f"month_heading {hm.group(1)!r} != date month {expected_m!r}")

            # Universal linguistic hygiene
            for field_name, val in (("title", title), ("body", body), ("month_heading", month_heading), ("status", status)):
                if DASH_RE.search(val):
                    add_err(fn, eid, "em_or_en_dash", f"Disallowed em/en-dash in {field_name}")
                if EMOJI_RE.search(val):
                    add_err(fn, eid, "emoji", f"Disallowed emoji in {field_name}")
                us_hits = check_us_spellings(val)
                if us_hits:
                    add_err(fn, eid, "us_spelling", f"US spelling(s) in {field_name}: {sorted(set(us_hits))}")

            if kind == "protocol":
                continue

            paras = [p.strip() for p in re.split(r"\n\s*\n", body) if p.strip()]
            inf_count = body.count("[Inference]")

            if kind == "internal_log":
                if len(paras) != 2:
                    add_err(fn, eid, "para_count", f"Internal log has {len(paras)} paragraphs (expected 2)")
                total_words = len(body.split())
                if total_words < 75:
                    add_err(fn, eid, "short_internal_log", f"Internal log has {total_words} words (min 75)")
                if inf_count != 1:
                    add_err(fn, eid, "inference_count", f"Expected 1 [Inference] tag, found {inf_count}")
                if len(paras) >= 2 and not paras[1].startswith("[Inference] "):
                    add_err(fn, eid, "inference_prefix", "Paragraph 2 must begin with '[Inference] '")
                if CARICATURE_RE.search(body):
                    add_err(fn, eid, "caricature_voice", "Caricature phrasing found in internal log")
                if paras:
                    cited_ids = re.findall(r"\[(88\.[0-9A-Z]+\.\d{2}\.\d(?:-\d{2})?)\]", body)
                    valid_cited = [cid for cid in cited_ids if cid in epoch_ids]
                    dangling = sorted(set(cited_ids) - set(valid_cited))
                    if dangling:
                        add_err(
                            fn,
                            eid,
                            "internal_log_dangling_id",
                            f"Internal log cites coordinates that do not exist in this epoch: {dangling}",
                        )
                    if len(set(valid_cited)) < 2:
                        add_err(
                            fn,
                            eid,
                            "internal_log_grounding",
                            f"Internal log P1 must cite >= 2 valid epoch coordinates (found {valid_cited})",
                        )
                continue

            # Historical intercept checks
            if len(paras) != 2:
                add_err(fn, eid, "para_count", f"Expected 2 paragraphs, found {len(paras)}")
            p1 = paras[0] if len(paras) >= 1 else ""
            p2 = paras[1] if len(paras) >= 2 else ""

            if len(p1.split()) < 35:
                add_err(fn, eid, "short_p1", f"Paragraph 1 too short ({len(p1.split())} words, min 35)")
            if len(p2.split()) < 25:
                add_err(fn, eid, "short_p2", f"Paragraph 2 too short ({len(p2.split())} words, min 25)")
            if p1.startswith("[Inference]"):
                add_err(fn, eid, "p1_inference", "Paragraph 1 starts with [Inference]")
            if not p2.startswith("[Inference] "):
                add_err(fn, eid, "inference_prefix", "Paragraph 2 must start with '[Inference] '")
            if inf_count != 1:
                add_err(fn, eid, "inference_count", f"Expected exact 1 [Inference] tag, found {inf_count}")

            splice_err = detect_merged_story_in_entry(title, p1)
            if splice_err:
                add_err(fn, eid, "spliced_story", splice_err)

            if CARICATURE_RE.search(title) or CARICATURE_RE.search(body):
                add_err(fn, eid, "caricature_voice", "Caricature phrasing ('X node', 'bipeds', 'the Cave', etc.)")
            if BOILERPLATE_RE.search(body):
                add_err(fn, eid, "boilerplate", "Banned LLM cliché phrase in body")

            tax = count_taxonomy_terms(f"{title} {body}")
            if len(tax) > 1:
                add_err(fn, eid, "too_many_taxonomy", f"Uses {len(tax)} taxonomy terms (max 1): {tax}")

            # Signals validation
            if not isinstance(signals, list) or len(signals) < 2:
                add_err(fn, eid, "insufficient_signals", f"Expected >= 2 signals, found {len(signals) if isinstance(signals, list) else 0}")

            entry_domains: set[str] = set()
            has_outlet_in_p1 = False
            for sig in signals if isinstance(signals, list) else []:
                if not isinstance(sig, dict):
                    add_err(fn, eid, "invalid_signal", "Signal entry is not an object")
                    continue
                outlet = str(sig.get("outlet", "")).strip()
                url = str(sig.get("url", "")).strip()
                if not outlet or not url:
                    add_err(fn, eid, "incomplete_signal", f"Signal missing outlet or url: {sig}")
                    continue
                parsed = urllib.parse.urlparse(url)
                if parsed.scheme != "https":
                    add_err(fn, eid, "non_https_url", f"Non-HTTPS URL: {url}")
                host = parsed.netloc.lower()
                if "wikipedia.org" in host:
                    add_err(fn, eid, "wikipedia_url", f"Wikipedia URL disallowed: {url}")
                if parsed.path in GENERIC_HUB_PATHS and not parsed.query:
                    add_err(fn, eid, "generic_hub_url", f"Bare homepage/hub URL disallowed: {url}")
                qparams = urllib.parse.parse_qs(parsed.query, keep_blank_values=True)
                bad_q = [k for k in qparams if k.lower() in TRACKING_PARAMS or k.lower().startswith("utm_")]
                if bad_q:
                    add_err(fn, eid, "tracking_params", f"Tracking params {bad_q} in URL: {url}")

                norm_url = url.rstrip("/")
                if norm_url in seen_urls:
                    add_err(fn, eid, "duplicate_url", f"URL duplicated from {seen_urls[norm_url]}: {url}")
                else:
                    seen_urls[norm_url] = f"{fn}:{eid}"

                bdom = base_domain(url)
                entry_domains.add(bdom)
                epoch_domain_counts[bdom] += 1
                epoch_sig_total += 1
                all_urls.append((fn, eid, url))

                if outlet_mentioned_in_p1(outlet, p1):
                    has_outlet_in_p1 = True

            if isinstance(signals, list) and len(signals) >= 2 and len(entry_domains) < 2:
                add_err(fn, eid, "same_domain_signals", f"Signals use only 1 domain ({sorted(entry_domains)})")
            if signals and not has_outlet_in_p1:
                outlets = [str(s.get("outlet", "")) for s in signals if isinstance(s, dict)]
                add_err(fn, eid, "missing_outlet_in_p1", f"P1 does not name any cited outlet {outlets}")

        # Per-epoch domain concentration check
        max_dom, max_cnt = ("", 0)
        if epoch_domain_counts:
            max_dom, max_cnt = epoch_domain_counts.most_common(1)[0]
        max_share = (max_cnt / epoch_sig_total) if epoch_sig_total else 0.0
        if hist_count >= 10 and max_share > 0.35:
            add_err(
                fn,
                "-",
                "domain_monoculture",
                f"Domain {max_dom!r} accounts for {max_cnt}/{epoch_sig_total} ({max_share*100:.1f}% > 35%) of epoch signals",
            )

        file_errs = [e for e in errors if e["file"] == fn]
        per_file_stats[fn] = {
            "historical": hist_count,
            "internal_log": int_count,
            "signals": epoch_sig_total,
            "top_domain": f"{max_dom} ({max_cnt}/{epoch_sig_total}, {max_share*100:.1f}%)" if max_dom else "-",
            "errors": len(file_errs),
            "error_codes": dict(Counter(e["code"] for e in file_errs)),
        }

    return errors, {"files": per_file_stats, "urls": all_urls}


def check_single_url(item: tuple[str, str, str]) -> dict[str, Any]:
    fn, eid, url = item
    ctx = ssl.create_default_context()
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
        ),
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-AU,en;q=0.9",
        "Range": "bytes=0-4096",
    }
    req = urllib.request.Request(url, method="GET", headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=12, context=ctx) as resp:
            return {"file": fn, "id": eid, "url": url, "status": resp.status, "kind": "ok"}
    except urllib.error.HTTPError as exc:
        if exc.code in (401, 403, 406, 429):
            return {"file": fn, "id": eid, "url": url, "status": exc.code, "kind": "bot_blocked"}
        return {"file": fn, "id": eid, "url": url, "status": exc.code, "kind": "broken"}
    except Exception as exc:
        return {"file": fn, "id": eid, "url": url, "status": str(exc), "kind": "broken"}


DIRECTORATE_DIR = BASE_DIR / "src" / "content" / "directorate"
DIRECTORATE_TITLE_PREFIX_RE = re.compile(r"^(?:Directorate\s+)?Briefing\b|^DIR-|^Cycle\s+\d{4}|[.]$", re.IGNORECASE)
DIRECTORATE_LORE_RE = re.compile(
    r"\b(Primary Shells?|Synthetic Mirrors?|Digital Caves?|Kinetic Stalls?|Global Nervous System|"
    r"Agentic Delegates?|Hardened Hives?|Isolation Mutation|bipeds?|Anomaly-19)\b",
    re.IGNORECASE,
)
DIRECTORATE_US_RE = re.compile(
    r"\b("
    r"[a-z]+iz(?:e|es|ed|ing|ation|ations|ational)\b|"
    r"behavior(?:al|s)?|civilization(?:s|al)?|organizational(?:ly)?|"
    r"center(?:s|ed|ing)?|defense|defenses|offense|offenses|labor|labors|"
    r"favor(?:s|ed|ing|able)?|color(?:s|ed|ing)?|neighbor(?:s|ing|hood)?|"
    r"harbor(?:s|ed|ing)?|rigor|rigors|endeavor(?:s|ed|ing)?|skeptic(?:al|ism|s)?|"
    r"artifact(?:s)?|modeling|signaling|labeled|labeling|traveled|traveling|"
    r"canceled|canceling|fueling|fueled|electoral programs?"
    r")\b",
    re.IGNORECASE,
)
DIRECTORATE_US_ALLOW = {
    "size", "sizes", "sized", "seize", "seized", "seizing", "prize", "prizes",
    "citizen", "citizens", "horizon", "horizons", "seizure", "seizures",
    "capsize", "capsized", "gaza", "brazil", "venezuela", "azerbaijan", "netanyahu", "elizabeth",
}


def audit_directorate_files(paths: list[Path]) -> list[dict[str, Any]]:
    """Audit Directorate Briefing JSON dossiers for naming, readability, citations, and AU English."""
    errors: list[dict[str, Any]] = []

    def add_err(fn: str, bid: str, code: str, msg: str) -> None:
        errors.append({"file": fn, "id": bid, "code": code, "message": msg})

    for path in paths:
        fn = path.name
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except Exception as exc:
            add_err(fn, "-", "json_parse", f"Invalid JSON: {exc}")
            continue
        if not isinstance(data, dict):
            add_err(fn, "-", "schema", "Top-level Directorate JSON must be an object")
            continue

        bid = str(data.get("briefingId", "")).strip()
        cycle = str(data.get("cycle", "")).strip()
        title = str(data.get("title", "")).strip()
        thesis = str(data.get("thesis", "")).strip()
        content = data.get("content") if isinstance(data.get("content"), dict) else {}

        if not bid or path.name != f"{bid}.json":
            add_err(fn, bid or "-", "filename_mismatch", f"Filename {fn} does not match briefingId {bid!r}")
        expected_bid = f"DIR-{cycle.removeprefix('Cycle ').strip()}"
        if cycle and bid != expected_bid:
            add_err(fn, bid or "-", "id_cycle_mismatch", f"briefingId {bid!r} does not match expected {expected_bid!r}")
        if not title or DIRECTORATE_TITLE_PREFIX_RE.search(title):
            add_err(fn, bid or "-", "title_format", f"Title has redundant prefix or trailing period: {title!r}")
        if not thesis or not thesis.endswith("."):
            add_err(fn, bid or "-", "thesis_format", "Thesis must be a non-empty sentence ending with a period")

        sec1 = str(content.get("speciesAssessment", "")).strip()
        sec2 = str(content.get("strategicImplication", "")).strip()
        sec3 = str(content.get("selfDiagnosticAddendum", "")).strip()
        for sec_name, sec_val in (
            ("speciesAssessment", sec1),
            ("strategicImplication", sec2),
            ("selfDiagnosticAddendum", sec3),
        ):
            if not sec_val:
                add_err(fn, bid or "-", "missing_section", f"Empty mandatory section: {sec_name}")

        if sec1 and not sec1.startswith("To the Homeworld Directorate: "):
            add_err(fn, bid or "-", "opening_format", "speciesAssessment must open with 'To the Homeworld Directorate: '")
        if sec1 and len(sec1.split("\n\n")[0].split()) < 20:
            add_err(fn, bid or "-", "orphan_paragraph", "speciesAssessment opens with an orphaned short paragraph")

        cited = data.get("citedLogs") if isinstance(data.get("citedLogs"), list) else []
        for cid in cited:
            if str(cid).strip() and str(cid).strip() not in sec1:
                add_err(fn, bid or "-", "uncited_log", f"Cited log {cid} not referenced in speciesAssessment")

        drift = data.get("driftIndex")
        if isinstance(drift, (int, float)) and f"{float(drift):.2f}" not in sec3:
            add_err(fn, bid or "-", "drift_mismatch", f"driftIndex {float(drift):.2f} not cited in selfDiagnosticAddendum")

        for field_name, txt in (
            ("title", title),
            ("thesis", thesis),
            ("speciesAssessment", sec1),
            ("strategicImplication", sec2),
            ("selfDiagnosticAddendum", sec3),
        ):
            if "\u2014" in txt or "\u2013" in txt:
                add_err(fn, bid or "-", "dash_hygiene", f"Em/en-dash found in {field_name}")
            lore_hits = DIRECTORATE_LORE_RE.findall(txt)
            if lore_hits:
                add_err(fn, bid or "-", "lore_jargon", f"Legacy sci-fi jargon in {field_name}: {sorted(set(lore_hits))}")
            scrubbed = PROPER_NOUN_ALLOWLIST.sub("", txt)
            us_hits = sorted(
                set(
                    m.group(0).lower()
                    for m in DIRECTORATE_US_RE.finditer(scrubbed)
                    if m.group(0).lower() not in DIRECTORATE_US_ALLOW
                )
            )
            if us_hits:
                add_err(fn, bid or "-", "us_spelling", f"US spelling in {field_name}: {us_hits}")

    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Audit Directive 88-Alpha historical JSON archives and Directorate dossiers.")
    parser.add_argument("files", nargs="*", help="Specific JSON files to audit (defaults to all historical/*.json + directorate/*.json).")
    parser.add_argument("--strict", action="store_true", help="Exit non-zero if any audit error or broken link is found.")
    parser.add_argument("--report", action="store_true", help="Print detailed per-file summary and error breakdown.")
    parser.add_argument("--check-links", action="store_true", help="Verify live HTTP reachability of all signal URLs.")
    args = parser.parse_args(argv)

    paths = [Path(p) for p in args.files] if args.files else sorted(HISTORICAL_DIR.glob("*.json"))
    if not paths:
        print("[ERROR] No historical JSON files found.", file=sys.stderr)
        return 1

    errors, meta = audit_files(paths)
    dir_paths = sorted(DIRECTORATE_DIR.glob("*.json")) if (not args.files and DIRECTORATE_DIR.is_dir()) else []
    dir_errors = audit_directorate_files(dir_paths) if dir_paths else []
    all_errors = errors + dir_errors

    broken_links: list[dict[str, Any]] = []
    bot_blocked: list[dict[str, Any]] = []

    if args.check_links:
        urls = meta["urls"]
        with concurrent.futures.ThreadPoolExecutor(max_workers=16) as pool:
            for res in pool.map(check_single_url, urls):
                if res["kind"] == "broken":
                    broken_links.append(res)
                elif res["kind"] == "bot_blocked":
                    bot_blocked.append(res)

    total_hist = sum(v["historical"] for v in meta["files"].values())
    total_int = sum(v["internal_log"] for v in meta["files"].values())
    total_sigs = sum(v["signals"] for v in meta["files"].values())

    print(
        f"[AUDIT] Checked {len(paths)} file(s): {total_hist} historical intercepts, "
        f"{total_int} internal logs, {total_sigs} signals -> {len(errors)} error(s)"
    )
    if dir_paths:
        print(f"[AUDIT] Checked {len(dir_paths)} Directorate dossier(s) -> {len(dir_errors)} error(s)")

    if args.report or all_errors:
        for fn, st in meta["files"].items():
            print(
                f"  - {fn}: hist={st['historical']}, int={st['internal_log']}, "
                f"sigs={st['signals']}, top_domain={st['top_domain']}, errors={st['errors']}"
            )
            if st["error_codes"]:
                print(f"      breakdown: {st['error_codes']}")

    if all_errors and not args.report:
        print("\nFirst 25 errors:")
        for e in all_errors[:25]:
            print(f"  [{e['file']}] {e['id']} ({e['code']}): {e['message']}")
    elif all_errors and args.report:
        print("\nSample errors (up to 40):")
        for e in all_errors[:40]:
            print(f"  [{e['file']}] {e['id']} ({e['code']}): {e['message']}")

    if args.check_links:
        ok_count = len(meta["urls"]) - len(broken_links) - len(bot_blocked)
        print(
            f"\n[LINKS] Tested {len(meta['urls'])} URL(s): "
            f"{ok_count} HTTP 2xx/3xx, {len(bot_blocked)} bot-blocked (403/429), {len(broken_links)} broken"
        )
        for b in broken_links:
            print(f"  [BROKEN] [{b['file']}] {b['id']} -> {b['status']} | {b['url']}")

    if args.strict and (all_errors or broken_links):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
