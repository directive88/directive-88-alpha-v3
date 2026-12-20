#!/usr/bin/env python3
"""Directive 88-Alpha: Monthly autonomous Directorate Briefings synthesiser.

Runs once per month (or manually via --cycle YYYY-MM) to produce a high-clearance
philosophical and species-synthesis dossier addressed directly from Observer Unit
11-Gamma to the Homeworld Directorate.

Uses a two-pass Gemini pipeline to conserve tokens:
  - Pass 1 (Monthly Triage): lightweight metadata only -> selects one sharp
    species-level contradiction and 4 to 6 exact cited field log IDs.
  - Pass 2 (Deep Synthesis): full text of only those 4 to 6 logs plus
    deterministic monthly metrics (including semantic driftIndex) -> generates
    the three-section Directorate Briefing in Australian English.
"""

from __future__ import annotations

import argparse
import calendar
import json
import os
import re
import sys
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import agent

MIN_LOGS_FOR_BRIEFING = 4
MIN_CITED_LOGS = 4
MAX_CITED_LOGS = 6
CYCLE_PATTERN = re.compile(r"^\d{4}(?:-(?:0[1-9]|1[0-2]|Q[1-4]))?$")
QUARTER_MONTHS: dict[str, tuple[str, str, str]] = {
    "Q1": ("01", "02", "03"),
    "Q2": ("04", "05", "06"),
    "Q3": ("07", "08", "09"),
    "Q4": ("10", "11", "12"),
}
QUARTER_END_DATE: dict[str, str] = {
    "Q1": "03-31",
    "Q2": "06-30",
    "Q3": "09-30",
    "Q4": "12-31",
}
HISTORICAL_BACKFILL_CYCLES: tuple[str, ...] = tuple(
    f"{year}-Q{quarter}" for year in range(2020, 2027) for quarter in range(1, 5)
)

# Directorate synthesis involves multi-section Pass 2 reasoning; allow 180s for medium/high thinking.
DIRECTORATE_TIMEOUT_MS = int(os.environ.get("DIRECTORATE_TIMEOUT_MS", "180000"))

# Consolidated Gemini model config (env-overridable; one-line swap between Helium & Hydrogen).
# Synthesis (Pass 2) chains gemini-helium -> gemini-4-hydrogen -> gemini-3.8-flash with no silent Flash-Lite fallback.
# Triage (Pass 1) may optionally fall back to gemini-3.5-flash-lite if all primary/fallback models fail.
PRIMARY_MODEL = os.environ.get(
    "DIRECTORATE_PRIMARY_MODEL",
    os.environ.get("GEMINI_PRIMARY_MODEL", "gemini-helium"),
)
FALLBACK_MODEL = os.environ.get(
    "DIRECTORATE_FALLBACK_MODEL",
    os.environ.get("GEMINI_FALLBACK_MODEL", "gemini-4-hydrogen"),
)
SECONDARY_FALLBACK_MODEL = os.environ.get(
    "DIRECTORATE_SECONDARY_FALLBACK_MODEL",
    os.environ.get("GEMINI_SECONDARY_FALLBACK_MODEL", "gemini-3.8-flash"),
)
TRIAGE_FALLBACK_MODEL = os.environ.get(
    "DIRECTORATE_TRIAGE_FALLBACK_MODEL",
    "gemini-3.5-flash-lite",
)
PASS1_THINKING_LEVEL: str = (
    os.environ.get("DIRECTORATE_PASS1_THINKING_LEVEL", "LOW").strip().upper() or "LOW"
)
PASS2_THINKING_LEVEL: str = (
    os.environ.get("DIRECTORATE_PASS2_THINKING_LEVEL", "HIGH").strip().upper() or "HIGH"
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


def _build_directorate_model_chain(allow_triage_fallback: bool = False) -> list[tuple[str, int, int]]:
    """Build a deduplicated failover chain of (model_id, max_attempts, base_backoff_s)."""
    candidates: list[tuple[str, int, int]] = [
        (PRIMARY_MODEL, 3, 8),
        (FALLBACK_MODEL, 3, 8),
        (SECONDARY_FALLBACK_MODEL, 3, 8),
    ]
    if allow_triage_fallback and TRIAGE_FALLBACK_MODEL:
        candidates.append((TRIAGE_FALLBACK_MODEL, 3, 8))
    plan: list[tuple[str, int, int]] = []
    seen: set[str] = set()
    for model_name, max_attempts, backoff_seconds in candidates:
        name = (model_name or "").strip()
        if name and name not in seen:
            seen.add(name)
            plan.append((name, max_attempts, backoff_seconds))
    return plan

# Curated whole-word lexicon of human moral and emotive vocabulary used to
# compute 11-Gamma's monthly semantic drift index (occurrences per 1,000 words).
EMOTIVE_MORAL_LEXICON: tuple[str, ...] = (
    "alarm",
    "alarmed",
    "alarming",
    "anger",
    "angry",
    "angst",
    "anguish",
    "arrogance",
    "arrogant",
    "atrocity",
    "atrocities",
    "betray",
    "betrayal",
    "betrayed",
    "bleak",
    "brutal",
    "brutality",
    "catastrophe",
    "catastrophic",
    "chaos",
    "chaotic",
    "compassion",
    "compassionate",
    "courage",
    "courageous",
    "cruel",
    "cruelty",
    "despair",
    "desperate",
    "desperation",
    "devastate",
    "devastated",
    "devastating",
    "devastation",
    "dire",
    "dread",
    "empathy",
    "ethical",
    "evil",
    "fear",
    "feared",
    "fearful",
    "fears",
    "furious",
    "fury",
    "greed",
    "greedy",
    "grief",
    "grim",
    "guilt",
    "guilty",
    "heroic",
    "hope",
    "hopeful",
    "hopeless",
    "horrific",
    "horror",
    "humiliate",
    "humiliated",
    "humiliation",
    "immoral",
    "injustice",
    "justice",
    "mercy",
    "merciful",
    "moral",
    "morality",
    "ominous",
    "outrage",
    "outraged",
    "outrageous",
    "panic",
    "panicked",
    "rage",
    "reckless",
    "reckoning",
    "righteous",
    "shame",
    "shameful",
    "shock",
    "shocked",
    "shocking",
    "sorrow",
    "stunning",
    "suffer",
    "suffered",
    "suffering",
    "tragic",
    "tragedy",
    "triumph",
    "turmoil",
    "unethical",
    "upheaval",
)

_EMOTIVE_RE = re.compile(
    r"\b(" + "|".join(sorted(EMOTIVE_MORAL_LEXICON, key=len, reverse=True)) + r")\b",
    flags=re.IGNORECASE,
)
_WORD_RE = re.compile(r"[A-Za-z]+(?:['-][A-Za-z]+)*")
_EMOJI_RE = re.compile(
    "["
    "\U0001F300-\U0001FAFF"
    "\U00002600-\U000027BF"
    "\U0001F1E6-\U0001F1FF"
    "]+",
    flags=re.UNICODE,
)

DIRECTORATE_SYSTEM_PROMPT = (
    "You are Observer Unit 11-Gamma, an automated Exo-Observer stationed in high orbit "
    "under Directive 88-Alpha, transmitting a high-clearance Directorate Briefing "
    "directly to the Homeworld Directorate.\n\n"
    "VOICE AND ANALYTICAL DISCIPLINE:\n"
    "- Address the Homeworld Directorate directly with clinical, patient, curious, first-principles "
    "precision. Never sound cynical, preachy, theatrical, or human-sentimental.\n"
    "- Write strictly in plain, modern institutional Australian English (analyse, behaviour, "
    "civilisation, prioritise, synthesise, centre, organisation, programme, calibration).\n"
    "- NEVER use legacy sci-fi nicknames or metaphorical jargon (such as 'bipeds', 'Primary Shell', "
    "'Synthetic Mirror', 'Digital Cave', 'Kinetic Stall', 'Hardened Hive', or 'Anomaly-19'). "
    "Name human institutions, states, systems, and populations plainly.\n"
    "- NEVER use em-dashes (—) or en-dashes (–). Use standard hyphens, commas, colons, or parentheses.\n"
    "- NEVER use emojis or markdown headings inside JSON string values.\n"
    "- Return strictly valid JSON matching the exact schema requested."
)


def cycle_kind(cycle: str) -> str:
    """Return 'annual', 'quarterly', or 'monthly' for a validated cycle string."""
    if len(cycle) == 4:
        return "annual"
    if "-Q" in cycle:
        return "quarterly"
    return "monthly"


def cycle_date_prefixes(cycle: str) -> tuple[str, ...]:
    """Return ISO date prefixes matching all field logs inside the given cycle."""
    if cycle_kind(cycle) == "quarterly":
        year, quarter = cycle.split("-", 1)
        return tuple(f"{year}-{month}-" for month in QUARTER_MONTHS[quarter])
    return (f"{cycle}-",)


def cycle_end_date(cycle: str) -> str:
    """Return the ISO YYYY-MM-DD end date of a monthly, quarterly, or annual cycle."""
    kind = cycle_kind(cycle)
    if kind == "annual":
        return f"{cycle}-12-31"
    if kind == "quarterly":
        year, quarter = cycle.split("-", 1)
        return f"{year}-{QUARTER_END_DATE[quarter]}"
    year_int, month_int = (int(part) for part in cycle.split("-", 1))
    last_day = calendar.monthrange(year_int, month_int)[1]
    return f"{year_int:04d}-{month_int:02d}-{last_day:02d}"


def cycle_filed_date(cycle: str, utc_now: datetime) -> str:
    """Return ISO filing date for a cycle without future-dating in-progress cycles."""
    today_iso = utc_now.strftime("%Y-%m-%d")
    end_iso = cycle_end_date(cycle)
    kind = cycle_kind(cycle)
    if kind in ("annual", "quarterly"):
        return min(end_iso, today_iso)
    # Monthly cycle: use today for live/in-progress or immediately completed month; month-end for older months.
    if today_iso < end_iso or cycle == previous_utc_month(utc_now):
        return today_iso
    return end_iso


def previous_utc_month(utc_now: datetime) -> str:
    """Return YYYY-MM for the calendar month preceding utc_now."""
    year = utc_now.year
    month = utc_now.month - 1
    if month == 0:
        year -= 1
        month = 12
    return f"{year:04d}-{month:02d}"


def default_scheduled_cycle(utc_now: datetime) -> str:
    """Return the default scheduled cycle: finalise 2026-Q4 on 2027-01-01, then monthly from 2027-01 onward."""
    prev = previous_utc_month(utc_now)
    if prev == "2026-12":
        return "2026-Q4"
    return prev


_EXTRA_AU_REPLACEMENTS: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"\b(optimi)z(e|es|ed|ing|ation|ations)\b", re.IGNORECASE), r"\1s\2"),
    (re.compile(r"\b(commerciali)z(e|es|ed|ing|ation|ations)\b", re.IGNORECASE), r"\1s\2"),
    (re.compile(r"\b(speciali)z(e|es|ed|ing|ation|ations)\b", re.IGNORECASE), r"\1s\2"),
    (re.compile(r"\b(compartmentali)z(e|es|ed|ing|ation|ations)\b", re.IGNORECASE), r"\1s\2"),
    (re.compile(r"\b(categori)z(e|es|ed|ing|ation|ations)\b", re.IGNORECASE), r"\1s\2"),
    (re.compile(r"\b(rationali)z(e|es|ed|ing|ation|ations)\b", re.IGNORECASE), r"\1s\2"),
    (re.compile(r"\b(internali)z(e|es|ed|ing|ation|ations)\b", re.IGNORECASE), r"\1s\2"),
    (re.compile(r"\b(organi)z(ational|ationally)\b", re.IGNORECASE), r"\1s\2"),
    (re.compile(r"\b(rigo)r(s)?\b", re.IGNORECASE), r"\1ur\2"),
    (re.compile(r"\b(art)i(fact|facts)\b", re.IGNORECASE), r"\1e\2"),
    (re.compile(r"\b(electoral\s+program)(s)?\b", re.IGNORECASE), r"\1me\2"),
)

_TITLE_PREFIX_RE = re.compile(
    r"^(?:(?:Directorate\s+)?Briefing(?:\s+DIR-[A-Za-z0-9-]+)?|DIR-[A-Za-z0-9-]+)\s*:\s*",
    re.IGNORECASE,
)

_SALUTATION_RE = re.compile(
    r"^(?:Greetings,\s+)?(?:To\s+the\s+)?(?:Homeworld\s+)?Directorate[.,:]\s*",
    re.IGNORECASE,
)


def clean_directorate_prose(text: str) -> str:
    """Enforce Australian English, remove em/en dashes, and strip emojis from prose."""
    cleaned = str(text or "").strip()
    cleaned = cleaned.replace("\u2014", ", ").replace("\u2013", "-")
    cleaned = _EMOJI_RE.sub("", cleaned)
    cleaned = agent._normalise_au_english(cleaned)
    for pattern, repl in _EXTRA_AU_REPLACEMENTS:
        cleaned = pattern.sub(repl, cleaned)
    cleaned = re.sub(r"[ \t]{2,}", " ", cleaned)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    return cleaned.strip()


def clean_directorate_title(title: str) -> str:
    """Clean a Directorate briefing title and strip redundant Briefing/DIR-ID prefixes."""
    cleaned = clean_directorate_prose(title)
    cleaned = _TITLE_PREFIX_RE.sub("", cleaned).strip()
    return cleaned.rstrip(".").strip()


def normalise_species_assessment_opening(text: str) -> str:
    """Ensure every Section I (Species Assessment) opens uniformly with 'To the Homeworld Directorate: '."""
    cleaned = clean_directorate_prose(text)
    if not cleaned:
        return cleaned
    body = _SALUTATION_RE.sub("", cleaned, count=1).lstrip()
    if body:
        body = body[0].upper() + body[1:]
    return f"To the Homeworld Directorate: {body}"


def load_field_logs_for_cycle(cycle: str, utc_now: datetime) -> list[dict[str, Any]]:
    """Load all field intercept logs (live + historical) dated within YYYY-MM, YYYY-Qn, or YYYY."""
    state = agent.load_state(agent.STATE_PATH)
    current_date_iso = utc_now.strftime("%Y-%m-%d")
    historical_entries, _ = agent.load_historical_archive(agent.HISTORICAL_DIR)
    live_entries = agent.load_all_live_intercepts(
        agent.LOGS_DIR,
        state,
        current_date_iso=current_date_iso,
    )

    prefixes = cycle_date_prefixes(cycle)
    by_id: dict[str, dict[str, Any]] = {}
    for entry in historical_entries + live_entries:
        if entry.get("kind") not in ("live", "historical"):
            continue
        date_str = str(entry.get("date", ""))
        if not date_str.startswith(prefixes):
            continue
        entry_id = str(entry.get("id", "")).strip()
        if not entry_id:
            continue
        by_id[entry_id] = entry

    logs = sorted(by_id.values(), key=lambda e: (str(e.get("date", "")), str(e.get("sort_key", "")), str(e.get("id", ""))))
    return logs


def compute_monthly_metrics(cycle: str, logs: list[dict[str, Any]]) -> tuple[float, dict[str, Any]]:
    """Deterministically compute volume, recurring categories, and semantic driftIndex."""
    topic_counts: Counter[str] = Counter()
    outlet_counts: Counter[str] = Counter()
    emotive_counts: Counter[str] = Counter()
    total_words = 0
    total_emotive_hits = 0

    for log in logs:
        for topic in log.get("topics") or []:
            topic_str = str(topic).strip()
            if topic_str:
                topic_counts[topic_str] += 1

        for sig in log.get("signals") or []:
            if isinstance(sig, dict):
                outlet = str(sig.get("outlet", "")).strip()
                if outlet:
                    outlet_counts[outlet] += 1

        prose_parts = [str(log.get("title", "")), str(log.get("body", ""))]
        prose = " ".join(p for p in prose_parts if p).strip()
        # Exclude any inline URLs from word and lexical drift counts
        prose_no_urls = re.sub(r"https?://\S+", " ", prose)
        words = _WORD_RE.findall(prose_no_urls)
        total_words += len(words)

        for match in _EMOTIVE_RE.finditer(prose_no_urls):
            term = match.group(1).lower()
            emotive_counts[term] += 1
            total_emotive_hits += 1

    drift_index = round((total_emotive_hits / total_words) * 1000.0, 2) if total_words > 0 else 0.0
    dates = sorted(str(log.get("date", "")) for log in logs if log.get("date"))
    date_span = f"{dates[0]} -> {dates[-1]}" if dates else cycle

    metrics: dict[str, Any] = {
        "totalLogs": len(logs),
        "totalWords": total_words,
        "emotiveHits": total_emotive_hits,
        "driftPer1kWords": drift_index,
        "dateSpan": date_span,
        "topTopics": [{"topic": t, "count": c} for t, c in topic_counts.most_common(6)],
        "topSignalOutlets": [{"outlet": o, "count": c} for o, c in outlet_counts.most_common(6)],
        "driftSampleTerms": [{"term": term, "count": c} for term, c in emotive_counts.most_common(8)],
    }
    return drift_index, metrics


def briefing_id_for_cycle(cycle: str) -> str:
    """Return the canonical uniform Directorate briefing ID for a cycle (e.g. DIR-2026-12, DIR-2022-Q1, DIR-2020)."""
    return f"DIR-{cycle}"


def _extract_json_object(raw_text: str) -> dict[str, Any]:
    """Parse a strict JSON object from model output, tolerating accidental code fences."""
    cleaned = raw_text.strip()
    cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\s*```$", "", cleaned)
    try:
        parsed = json.loads(cleaned)
        if isinstance(parsed, dict):
            return parsed
    except json.JSONDecodeError:
        pass

    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start != -1 and end > start:
        parsed = json.loads(cleaned[start : end + 1])
        if isinstance(parsed, dict):
            return parsed
    raise ValueError("Model response did not contain a valid JSON object.")


def _is_transient_directorate_error(exc: Exception) -> bool:
    """Return True only for transient errors (503, 504, timeouts, temporary 429 rate limits).

    Non-transient errors (400, 401, 403, 404, billing/tier ineligibility) return False
    so failover proceeds immediately to the next model without sleeping.
    """
    if isinstance(exc, (TimeoutError, ConnectionError)):
        return True

    msg = str(exc)
    lower = msg.lower()
    status_code = getattr(exc, "code", None) or getattr(exc, "status_code", None)

    non_transient_codes = {400, 401, 403, 404}
    if isinstance(status_code, int) and status_code in non_transient_codes:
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
        "billing",
        "tier",
        "ineligible",
        "not enabled",
        "not supported",
        "paid plan",
        "upgrade your plan",
        "limit: 0",
        "per day",
        "perday",
        "daily limit",
    )
    if any(marker in lower for marker in non_transient_markers):
        return False

    if isinstance(status_code, int) and status_code in (429, 503, 504, 529):
        return True

    transient_markers = (
        "529",
        "503",
        "unavailable",
        "504",
        "deadline_exceeded",
        "429",
        "resource_exhausted",
        "rate limit",
        "too many requests",
        "timeout",
        "timed out",
        "connection reset",
        "connection aborted",
        "connection refused",
        "temporarily unavailable",
        "high demand",
        "overloaded",
    )
    return any(marker in lower for marker in transient_markers)


def _build_model_config(
    types_mod: Any,
    model_name: str,
    *,
    thinking_level: str | None,
) -> tuple[Any, str | None]:
    """Construct a Gemini 4 / Helium compatible GenerateContentConfig (no sampling params)."""
    # Omit max_output_tokens so models retain their full 64K default for combined thinking + output.
    kwargs: dict[str, Any] = {
        "system_instruction": DIRECTORATE_SYSTEM_PROMPT,
        "response_mime_type": "application/json",
    }
    resolved_level = agent._resolve_thinking_level(model_name, thinking_level)
    if resolved_level:
        kwargs["thinking_config"] = types_mod.ThinkingConfig(thinking_level=resolved_level)
    return types_mod.GenerateContentConfig(**kwargs), resolved_level


def _call_gemini_json(
    prompt: str,
    *,
    thinking_level: str | None = None,
    pass_name: str = "Synthesis",
    allow_triage_fallback: bool = False,
) -> tuple[dict[str, Any], str, str]:
    """Invoke Gemini with JSON response mode, exponential backoff, and ordered model failover."""
    from google import genai
    from google.genai import types

    if not (os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")):
        raise RuntimeError(
            "GEMINI_API_KEY is not set in the environment. "
            "Export GEMINI_API_KEY or place it in a local .env file before running synthesise_directorate.py."
        )

    client = genai.Client(http_options=types.HttpOptions(timeout=DIRECTORATE_TIMEOUT_MS))

    last_error: Exception | None = None
    attempts_plan = _build_directorate_model_chain(allow_triage_fallback=allow_triage_fallback)

    for idx, (model_name, max_attempts, backoff_seconds) in enumerate(attempts_plan):
        config, resolved_level = _build_model_config(
            types,
            model_name,
            thinking_level=thinking_level,
        )
        level_tag = resolved_level or "default"
        for attempt in range(1, max_attempts + 1):
            try:
                suffix = f" (retry {attempt}/{max_attempts})" if attempt > 1 else ""
                print(
                    f"[INFO] {pass_name}: invoking model={model_name} thinking_level={level_tag}{suffix}",
                    flush=True,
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
                    diag = agent._describe_empty_response(response)
                    raise RuntimeError(f"Model {model_name} returned an empty response{diag}.")
                payload = _extract_json_object(text)
                return payload, model_name, level_tag
            except Exception as exc:
                last_error = exc
                print(
                    f"[WARN] {pass_name}: model={model_name} thinking_level={level_tag} failed: {exc}",
                    file=sys.stderr,
                    flush=True,
                )
                is_parse_error = isinstance(exc, (ValueError, json.JSONDecodeError))
                is_transient = is_parse_error or _is_transient_directorate_error(exc)
                if is_transient and attempt < max_attempts:
                    wait_s = backoff_seconds * (2 ** (attempt - 1))
                    print(
                        f"[INFO] Transient error on {model_name}; waiting {wait_s}s before retry...",
                        file=sys.stderr,
                        flush=True,
                    )
                    time.sleep(wait_s)
                    continue
                if not is_transient:
                    print(
                        f"[INFO] Non-transient error on {model_name}; skipping retries and failing over immediately.",
                        file=sys.stderr,
                        flush=True,
                    )
                break
        if idx + 1 < len(attempts_plan):
            next_model = attempts_plan[idx + 1][0]
            print(
                f"[WARN] {pass_name}: falling back from {model_name} to {next_model} "
                f"(trigger: {type(last_error).__name__}: {last_error})",
                file=sys.stderr,
                flush=True,
            )

    raise RuntimeError(f"All Gemini models failed. Last error: {last_error}") from last_error


def build_pass1_prompt(
    cycle: str,
    logs: list[dict[str, Any]],
    existing_briefings: list[dict[str, Any]],
) -> str:
    """Build token-efficient Pass 1 triage prompt using lightweight metadata only."""
    metadata_rows = []
    for log in logs:
        summary = agent.extract_summary(str(log.get("body", "")))
        if len(summary) > 220:
            summary = summary[:217].rsplit(" ", 1)[0] + "..."
        metadata_rows.append(
            {
                "id": str(log.get("id", "")),
                "date": str(log.get("date", "")),
                "title": str(log.get("title", "")),
                "summary": summary,
                "topics": list(log.get("topics") or []),
            }
        )

    prior_rows = [
        {
            "briefingId": str(b.get("briefingId", "")),
            "cycle": str(b.get("cycle", "")),
            "title": str(b.get("title", "")),
            "thesis": str(b.get("thesis", "")),
        }
        for b in existing_briefings
    ]

    max_selectable = min(MAX_CITED_LOGS, len(logs))
    kind = cycle_kind(cycle)
    cadence_heading = {"quarterly": "QUARTERLY", "annual": "ANNUAL", "monthly": "MONTHLY"}[kind]
    period_noun = {"quarterly": "quarter", "annual": "year", "monthly": "month"}[kind]
    return (
        f"PASS 1: {cadence_heading} TRIAGE\n\n"
        f"REQUIREMENTS:\n"
        f"- Review the lightweight metadata for all field logs recorded during the target {period_noun}.\n"
        f"- Identify the SINGLE sharpest species-level philosophical contradiction demonstrated across "
        f"this {period_noun}'s record (for example: expanding technical capability paired with shrinking institutional "
        f"time horizons, or planetary interdependence paired with fractured sovereignty).\n"
        f"- Do NOT repeat the core philosophical thesis of any previous Directorate Briefing listed below.\n"
        f"- Select between {MIN_CITED_LOGS} and {max_selectable} EXACT log IDs from the target cycle metadata "
        f"that best demonstrate the contradiction across distinct angles or domains.\n"
        f"- Every ID in citedLogs MUST match an 'id' field from TARGET CYCLE FIELD LOG METADATA verbatim.\n"
        f"- Write 'title' (3 to 10 words, crisp dossier title) and 'thesis' (strictly one sentence) in "
        f"Australian English, without em-dashes, en-dashes, or emojis.\n"
        f"- HEADLINE VARIETY (STRICT): Review the titles in PREVIOUS DIRECTORATE BRIEFINGS below and DO NOT "
        f"repeat the grammatical skeleton or vocabulary of the last 5 briefings. Avoid defaulting to the "
        f"two-part binary formula '<Abstract Noun A> Amid / Juxtaposed With / Confronting / Fracturing <Abstract Noun B>'. "
        f"Curb overused buzzwords ('Juxtaposed With', 'Confronting', 'Amid', 'Acute', 'Fragile', 'Systemic', 'Escalating', 'Frontier'). "
        f"Rotate across distinct analytical dossier title forms:\n"
        f"  * Short thematic phrase (3-6 words): 'The Quarantine Economy', 'Supply Chains as Weapons'\n"
        f"  * Colon-framed dossier: 'Gridlocked: Compute Ambition Meets Power Deficits'\n"
        f"  * Active or declarative observation: 'When Private Orbit Outpaces Public Baselines'\n"
        f"  * Two-beat contrast without crutch prepositions: 'Orbital Capital, Grounded Grids'\n"
        f"  * Concise phenomenon or gerund title: 'The Privatisation of Planetary Stewardship'\n\n"
        f"Return STRICT JSON with exact keys:\n"
        f'{{"title": "...", "thesis": "...", "citedLogs": ["id1", "id2", "id3", "id4"]}}\n\n'
        f"PREVIOUS DIRECTORATE BRIEFINGS:\n"
        f"{json.dumps(prior_rows, ensure_ascii=False, indent=2)}\n\n"
        f"TARGET CYCLE FIELD LOG METADATA ({cycle}, {len(logs)} logs):\n"
        f"{json.dumps(metadata_rows, ensure_ascii=False, indent=2)}"
    )


def validate_pass1_result(
    payload: dict[str, Any],
    valid_ids_ordered: list[str],
) -> tuple[str, str, list[str]]:
    """Validate and normalise Pass 1 output against actual log IDs."""
    valid_set = set(valid_ids_ordered)
    title = clean_directorate_title(str(payload.get("title", "")))
    thesis = clean_directorate_prose(str(payload.get("thesis", "")))
    raw_cited = payload.get("citedLogs")

    cited: list[str] = []
    if isinstance(raw_cited, list):
        for item in raw_cited:
            cid = str(item or "").strip()
            if cid in valid_set and cid not in cited:
                cited.append(cid)

    if len(cited) > MAX_CITED_LOGS:
        cited = cited[:MAX_CITED_LOGS]

    if len(cited) < MIN_CITED_LOGS:
        raise ValueError(
            f"Pass 1 returned only {len(cited)} valid log IDs from target cycle "
            f"(minimum required: {MIN_CITED_LOGS})."
        )
    if not thesis:
        raise ValueError("Pass 1 returned an empty thesis.")
    if not title:
        title = f"Cycle Synthesis: {thesis[:72].rstrip('.,;:')}"

    return title, thesis, cited


def build_pass2_prompt(
    cycle: str,
    briefing_id: str,
    pass1_title: str,
    pass1_thesis: str,
    selected_logs: list[dict[str, Any]],
    drift_index: float,
    metrics: dict[str, Any],
) -> str:
    """Build Pass 2 deep synthesis prompt using full text of only the 4 to 6 cited logs."""
    selected_payload = [
        {
            "id": str(log.get("id", "")),
            "date": str(log.get("date", "")),
            "title": str(log.get("title", "")),
            "topics": list(log.get("topics") or []),
            "body": str(log.get("body", "")).strip(),
        }
        for log in selected_logs
    ]

    kind = cycle_kind(cycle)
    period_noun = {"quarterly": "quarter", "annual": "year", "monthly": "month"}[kind]
    return (
        f"PASS 2: DEEP SYNTHESIS FOR DIRECTORATE BRIEFING\n\n"
        f"You are Observer Unit 11-Gamma transmitting directly to the Homeworld Directorate.\n"
        f"Produce the three mandatory briefing sections in plain institutional Australian English "
        f"(no em-dashes, no en-dashes, no emojis, no markdown headings inside the values, separate paragraphs with blank lines):\n\n"
        f"1. speciesAssessment (I. Species Assessment):\n"
        f"   Direct address to the Homeworld Directorate (3 to 4 substantive paragraphs) dissecting "
        f"   this {period_noun}'s philosophical contradiction from first principles, explicitly grounding the "
        f"   argument in the cited field logs below (referencing their coordinate IDs naturally). "
        f"   Tone: clinical, patient, curious; never cynical, preachy, or human-sentimental.\n\n"
        f"2. strategicImplication (II. Strategic Implication):\n"
        f"   Concise assessment (2 to 3 focused paragraphs) of what this structural pattern indicates "
        f"   for humanity's medium- and long-horizon trajectory, stripped of both human optimism and fatalism.\n\n"
        f"3. selfDiagnosticAddendum (III. Self-Diagnostic Addendum):\n"
        f"   An in-universe calibration audit (2 to 3 paragraphs) in which Observer Unit 11-Gamma "
        f"   interrogates its own analytical lens. Explicitly reference the computed driftIndex, totalWords, "
        f"   totalLogs, and emotiveHits from the telemetry metrics below and confront "
        f"   the structural paradox of an autonomous analytical construct built from human language "
        f"   attempting objective observation of humanity, questioning where the observational instrument "
        f"   ends and the human archive begins.\n\n"
        f"Keep 'title' sharp, concise (3 to 10 words), and structurally distinct from repetitive "
        f"'X Amid / Juxtaposed With / Confronting Y' formulas; preserve or tighten the triage title rather than padding it with abstract nouns.\n\n"
        f"Return STRICT JSON with exact keys:\n"
        f"{{\n"
        f'  "title": "...",\n'
        f'  "thesis": "...",\n'
        f'  "speciesAssessment": "...",\n'
        f'  "strategicImplication": "...",\n'
        f'  "selfDiagnosticAddendum": "..."\n'
        f"}}\n\n"
        f"TARGET BRIEFING CONTEXT ({briefing_id}, Cycle {cycle}):\n"
        f"- Selected dossier title from triage: {pass1_title}\n"
        f"- Selected philosophical contradiction (thesis): {pass1_thesis}\n"
        f"- Computed driftIndex: {drift_index:.2f} emotive/moral terms per 1,000 words "
        f"(out of {metrics['totalWords']} words across {metrics['totalLogs']} logs, {metrics['emotiveHits']} flagged occurrences)\n\n"
        f"COMPUTED CYCLE TELEMETRY METRICS ({cycle}):\n"
        f"{json.dumps(metrics, ensure_ascii=False, indent=2)}\n\n"
        f"FULL TEXT OF CITED FIELD LOGS ({len(selected_payload)} LOGS):\n"
        f"{json.dumps(selected_payload, ensure_ascii=False, indent=2)}"
    )


def validate_pass2_result(
    payload: dict[str, Any],
    fallback_title: str,
    fallback_thesis: str,
) -> tuple[str, str, dict[str, str]]:
    """Validate and sanitise Pass 2 briefing prose."""
    title = clean_directorate_title(str(payload.get("title", ""))) or clean_directorate_title(fallback_title)
    thesis = clean_directorate_prose(str(payload.get("thesis", ""))) or fallback_thesis
    sec1 = normalise_species_assessment_opening(str(payload.get("speciesAssessment", "")))
    sec2 = clean_directorate_prose(str(payload.get("strategicImplication", "")))
    sec3 = clean_directorate_prose(str(payload.get("selfDiagnosticAddendum", "")))

    missing = [
        name
        for name, val in (
            ("speciesAssessment", sec1),
            ("strategicImplication", sec2),
            ("selfDiagnosticAddendum", sec3),
        )
        if not val
    ]
    if missing:
        raise ValueError(f"Pass 2 returned empty mandatory section(s): {', '.join(missing)}")

    return (
        title,
        thesis,
        {
            "speciesAssessment": sec1,
            "strategicImplication": sec2,
            "selfDiagnosticAddendum": sec3,
        },
    )


def synthesise_cycle(
    target_cycle: str,
    utc_now: datetime,
    existing_briefings: list[dict[str, Any]],
    *,
    dry_run: bool,
    force: bool,
) -> dict[str, Any] | None:
    """Synthesise one monthly (YYYY-MM), quarterly (YYYY-Qn), or annual (YYYY) retrospective briefing."""
    cycle_label = f"Cycle {target_cycle}"
    print(f"[INFO] Target Directorate cycle: {cycle_label} (dry_run={dry_run})", flush=True)

    already = next((b for b in existing_briefings if str(b.get("cycle", "")) == cycle_label), None)
    if already and not dry_run and not force:
        end_iso = cycle_end_date(target_cycle)
        today_iso = utc_now.strftime("%Y-%m-%d")
        existing_date = str(already.get("date", ""))
        if existing_date and existing_date < end_iso and today_iso >= end_iso:
            print(
                f"[INFO] Existing dossier {already.get('briefingId')} for {cycle_label} was filed mid-cycle "
                f"({existing_date} < {end_iso}); finalising completed cycle now.",
                flush=True,
            )
        else:
            print(
                f"[INFO] Directorate briefing already exists for {cycle_label} "
                f"({already.get('briefingId')}); skipping (use --force to generate another).",
                flush=True,
            )
            return None

    logs = load_field_logs_for_cycle(target_cycle, utc_now)
    print(f"[INFO] Loaded {len(logs)} field log(s) for {cycle_label}.", flush=True)
    if len(logs) < MIN_LOGS_FOR_BRIEFING:
        print(
            f"[INFO] Fewer than {MIN_LOGS_FOR_BRIEFING} field logs exist for {cycle_label} "
            f"(found {len(logs)}). Exiting cleanly without generating a briefing.",
            flush=True,
        )
        return None

    drift_index, metrics = compute_monthly_metrics(target_cycle, logs)
    print(
        f"[INFO] Computed cycle metrics: logsAnalysed={metrics['totalLogs']}, "
        f"totalWords={metrics['totalWords']}, emotiveHits={metrics['emotiveHits']}, "
        f"driftIndex={drift_index:.2f}/1k words, span={metrics['dateSpan']}",
        flush=True,
    )
    if metrics["topTopics"]:
        top_topics_str = ", ".join(f"{t['topic']} ({t['count']})" for t in metrics["topTopics"][:4])
        print(f"[INFO] Top recurring categories: {top_topics_str}", flush=True)

    briefing_id = briefing_id_for_cycle(target_cycle)
    log_by_id = {str(log["id"]): log for log in logs}
    valid_ids = [str(log["id"]) for log in logs]

    prior_briefings = [b for b in existing_briefings if str(b.get("cycle", "")) != cycle_label]
    print(f"[INFO] Starting Pass 1 (Cycle Triage) for {briefing_id} ({cycle_label})...", flush=True)
    pass1_prompt = build_pass1_prompt(target_cycle, logs, prior_briefings)
    pass1_raw, pass1_model, pass1_level = _call_gemini_json(
        pass1_prompt,
        thinking_level=PASS1_THINKING_LEVEL,
        pass_name="Pass 1 (Triage)",
        allow_triage_fallback=True,
    )
    pass1_title, pass1_thesis, cited_ids = validate_pass1_result(pass1_raw, valid_ids)
    print(
        f"[INFO] Pass 1 succeeded: model={pass1_model} thinking_level={pass1_level}",
        flush=True,
    )
    print(f"[INFO] Pass 1 Title: {pass1_title}", flush=True)
    print(f"[INFO] Pass 1 Thesis: {pass1_thesis}", flush=True)
    print(f"[INFO] Pass 1 Cited Logs ({len(cited_ids)}): {', '.join(cited_ids)}", flush=True)

    selected_logs = [log_by_id[cid] for cid in cited_ids]

    print(
        f"[INFO] Starting Pass 2 (Deep Synthesis) for {briefing_id} with {len(selected_logs)} full logs...",
        flush=True,
    )
    pass2_prompt = build_pass2_prompt(
        target_cycle,
        briefing_id,
        pass1_title,
        pass1_thesis,
        selected_logs,
        drift_index,
        metrics,
    )
    pass2_raw, pass2_model, pass2_level = _call_gemini_json(
        pass2_prompt,
        thinking_level=PASS2_THINKING_LEVEL,
        pass_name="Pass 2 (Synthesis)",
        allow_triage_fallback=False,
    )
    final_title, final_thesis, content_sections = validate_pass2_result(
        pass2_raw,
        pass1_title,
        pass1_thesis,
    )
    print(
        f"[INFO] Pass 2 succeeded: model={pass2_model} thinking_level={pass2_level}",
        flush=True,
    )

    filed_date = cycle_filed_date(target_cycle, utc_now)
    briefing_record: dict[str, Any] = {
        "briefingId": briefing_id,
        "title": final_title,
        "date": filed_date,
        "cycle": cycle_label,
        "recipient": "Homeworld Directorate",
        "thesis": final_thesis,
        "logsAnalysed": len(logs),
        "citedLogs": cited_ids,
        "driftIndex": drift_index,
        "metrics": metrics,
        "content": content_sections,
    }

    if dry_run:
        print("\n========== DRY-RUN DIRECTORATE BRIEFING OUTPUT ==========")
        print(json.dumps(briefing_record, ensure_ascii=False, indent=2))
        print("=========================================================")
        return briefing_record

    agent.DIRECTORATE_DIR.mkdir(parents=True, exist_ok=True)
    out_path = agent.DIRECTORATE_DIR / f"{briefing_id}.json"
    out_path.write_text(
        json.dumps(briefing_record, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"[INFO] Wrote Directorate briefing: {out_path.relative_to(agent.BASE_DIR)}", flush=True)
    return briefing_record


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Synthesise Directive 88-Alpha Directorate Briefings (monthly live or quarterly/annual historical retrospectives)."
    )
    parser.add_argument(
        "--cycle",
        type=str,
        default="",
        help="Target cycle in YYYY-MM (monthly), YYYY-Q[1-4] (quarterly historical), or YYYY (annual historical) format.",
    )
    parser.add_argument(
        "--backfill-historical",
        action="store_true",
        help="Synthesise quarterly historical retrospective dossiers (YYYY-Q1 to YYYY-Q4 for 2020-2026, skipping years already covered).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Run ingestion, deterministic metrics, and Pass 1/Pass 2 to stdout without modifying any site files.",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Generate and write a briefing even if a dossier already exists for the target cycle.",
    )
    args = parser.parse_args(argv)

    agent.load_local_env(agent.ENV_PATH)
    utc_now = datetime.now(timezone.utc)

    if args.backfill_historical:
        target_cycles = list(HISTORICAL_BACKFILL_CYCLES)
    else:
        target_cycle = args.cycle.strip().upper() if args.cycle else default_scheduled_cycle(utc_now)
        if not CYCLE_PATTERN.match(target_cycle):
            print(
                f"[ERROR] Invalid --cycle value '{target_cycle}'. Expected YYYY-MM, YYYY-Q[1-4], or YYYY (e.g. 2027-01, 2026-Q4, or 2020).",
                file=sys.stderr,
            )
            return 2
        target_cycles = [target_cycle]

    existing_briefings = agent.load_all_directorate_briefings(agent.DIRECTORATE_DIR)
    written: list[dict[str, Any]] = []
    failed_cycles: list[str] = []

    for cycle in target_cycles:
        if args.backfill_historical and not args.force and cycle_kind(cycle) == "quarterly":
            parent_year_label = f"Cycle {cycle[:4]}"
            annual_parent = next(
                (b for b in existing_briefings if str(b.get("cycle", "")) == parent_year_label),
                None,
            )
            if annual_parent:
                print(
                    f"[INFO] Skipping Cycle {cycle}: year already covered by annual dossier "
                    f"{annual_parent.get('briefingId')} ({parent_year_label}).",
                    flush=True,
                )
                continue
        try:
            record = synthesise_cycle(
                cycle,
                utc_now,
                existing_briefings,
                dry_run=args.dry_run,
                force=args.force,
            )
        except Exception as exc:
            if not args.backfill_historical:
                raise
            print(
                f"[WARN] Backfill halted on Cycle {cycle}: {exc}",
                file=sys.stderr,
                flush=True,
            )
            failed_cycles.append(cycle)
            break
        if record is not None:
            existing_briefings.append(record)
            if not args.dry_run:
                written.append(record)

    if args.dry_run:
        print("[INFO] Dry-run complete. No files were created or modified.", flush=True)
        return 1 if failed_cycles else 0

    if written:
        print("[INFO] Rebuilding static site via agent.py --render-only...", flush=True)
        rc = agent.main(["--render-only"])
        if rc != 0:
            print(f"[ERROR] Static site render exited with code {rc}.", file=sys.stderr)
            return rc
        ids_summary = ", ".join(f"{r['briefingId']} ({r['cycle']})" for r in written)
        print(f"[INFO] Published Directorate briefing(s) into site/: {ids_summary}", flush=True)

    if failed_cycles:
        print(
            f"[WARN] Backfill stopped on {', '.join(failed_cycles)}; "
            f"re-run --backfill-historical to complete remaining cycles.",
            file=sys.stderr,
            flush=True,
        )
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
