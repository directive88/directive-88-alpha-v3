#!/usr/bin/env python3
"""One-off migration script to standardise 2019-2025 historical archive entries.

Rewrites ONLY the `body` field of historical entries from 2019-2025
(`src/content/historical/00_observance_2019.json` through `06_epoch_VI_2025.json`)
using the repository's configured Gemini SDK (`google-genai`) so they match the
clinical two-paragraph voice of the December 2026+ live feed:
  - Paragraph 1: Detached, empirical summary in plain institutional Australian
    English with all sci-fi lexicon and first-person narrator commentary removed.
  - Paragraph 2: A single causal analysis paragraph starting once with
    `[Inference] `, with no duplicate or mid-paragraph `[Inference]` markers.

All 2026+ entries (`07_epoch_VII_2026.json`, `src/content/logs/`,
`src/content/digests/`, `src/content/internal_logs/`), the Glossary entry
(`88.0.52.2-04`), and all entry metadata (IDs, dates, epochs, titles, signals,
and derived News Topics) are preserved verbatim.
"""

from __future__ import annotations

import argparse
import json
import os
import random
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parent.parent
HISTORICAL_DIR = BASE_DIR / "src" / "content" / "historical"
DEFAULT_STATE_FILE = BASE_DIR / "scripts" / ".standardise_archive_state.json"

MIN_TARGET_YEAR = 2019
MAX_TARGET_YEAR = 2025
GLOSSARY_ENTRY_IDS = {"88.0.52.2-04"}

# Consolidated Gemini config mirroring agent.py (one-line swap between Helium & Hydrogen).
PRIMARY_MODEL = os.environ.get("GEMINI_PRIMARY_MODEL", "gemini-helium")
FALLBACK_MODEL = os.environ.get("GEMINI_FALLBACK_MODEL", "gemini-4-hydrogen")
SECONDARY_FALLBACK_MODEL = os.environ.get("GEMINI_SECONDARY_FALLBACK_MODEL", "gemini-3.8-flash")
THINKING_LEVEL: str = (
    os.environ.get("GEMINI_THINKING_LEVEL", "LOW").strip().upper() or "LOW"
)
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
GEMINI_TIMEOUT_MS = int(os.environ.get("GEMINI_TIMEOUT_MS", "90000"))

SYSTEM_INSTRUCTION = """You are an editorial standardisation engine for Directive 88-Alpha.
Your task is to rewrite historical world-news archive entries from 2019-2025 so their prose matches the exact clinical, detached, two-paragraph institutional style of the December 2026+ archive.

Strict rules:
1. Structure: Output EXACTLY two paragraphs separated by a single blank line (no headline, no markdown headings, no bullet points, no bolding, no code fences, no preamble, no Verified Signals block).
2. Paragraph 1 (Empirical Summary):
   - Detached, factual, plain institutional Australian English.
   - Preserve all concrete facts, dates, figures, locations, actors, and named corroborating news outlets from the source entry.
   - Strip ALL literal sci-fi lexicon and lore jargon (for example: "bipeds", "bipedal hive", "Synthetic Mirror", "Synthetic Mirrors", "Primary Shell", "Primary Shells", "Digital Cave", "the Cave", "Hardened Hive", "Global Nervous System", "Agentic Delegate", "Kinetic Stall", "Kinetic Stalling", "Isolation Mutation", "Silence Protocol", "Anomaly-19", "Sol-3", "long-range atmospheric vessels", "organic units", "X node", "Overseer Command", "Observer Unit 11-Gamma", "Homeworld Directorate"). Replace any such phrases with plain real-world institutional equivalents (e.g. humans/civilians/residents, screens/social media, human body/public health, lockdowns/homes, nation-states, the internet, AI systems, supply-chain paralysis/lockdown, COVID-19, Earth, long-haul aircraft).
   - Remove ALL first-person narrator commentary or self-reference ("I", "my", "me", "we", "our", "the Observer", "I see the data differently", "we predict").
   - Never add facts or outlets that were not in the original entry.
3. Paragraph 2 (Causal Analysis):
   - Begin ONCE with `[Inference] ` at the very start of Paragraph 2.
   - NEVER repeat `[Inference]` anywhere else in Paragraph 2 or Paragraph 1.
   - Write 2 to 3 crisp, concrete analytical sentences diagnosing the underlying strategic, economic, political, or institutional mechanism using plain institutional language (no sci-fi jargon, no first-person pronouns).
   - Avoid vague LLM boilerplate ("the highest-likelihood explanation is", "the most probable explanation", "protracted institutional friction", "systemic exposure", "cascading disruption", "weighs competing strategic incentives", "highlights ongoing friction").
4. Language & Punctuation Hygiene:
   - Strictly Australian English (analyse, behaviour, civilisation, prioritising, synthesise, centre, organisation, programme, defence, labour, stabilise, characterise, polarise, neutralise), except inside official proper nouns such as "World Health Organization", "Department of Defense", or "Centers for Disease Control".
   - NEVER use em-dashes (—) or en-dashes (–). Use commas, colons, parentheses, or standard hyphens instead.
   - NEVER use emojis.
"""

# Forbidden sci-fi lexicon and caricature phrases to strip completely
FORBIDDEN_SCIFI_RE = re.compile(
    r"(?:"
    r"\bbipeds?\b|\bbipedal\b|"
    r"\bsynthetic mirrors?\b|"
    r"\bprimary shells?\b|"
    r"\bdigital caves?\b|\bthe cave\b|"
    r"\bhardened hives?\b|\bsovereign hives?\b|\bfortress nodes?\b|"
    r"\bglobal nervous system\b|"
    r"\bagentic delegates?\b|"
    r"\bkinetic stall(?:ing|s)?\b|\bkinetic-social\b|\bkinetic layer\b|"
    r"\bisolation mutation\b|"
    r"\bsilence protocol\b|"
    r"\banomaly-19\b|"
    r"\bsol-3\b|"
    r"\blong-range atmospheric vessels?\b|\batmospheric vessels?\b|\borganic units?\b|"
    r"\bobserver unit 11-gamma\b|\boverseer command\b|\bhomeworld directorate\b|"
    r"\b(?:the\s+)?[A-Z][a-zA-Z-]{1,20}\s+node\b"
    r")",
    re.IGNORECASE,
)

# First-person narrator voice (avoiding false positives on Roman numerals like "Phase I" / "Working Group I")
FIRST_PERSON_RE = re.compile(
    r"(?:"
    r"(?:^|[.!?]\s+|\n)I\s+[a-z]|"
    r"\b(?:I'm|I've|I'll|I'd|I see|I observe|I note|I find|I believe|I think|I view)\b|"
    r"\b(?:we predict|we observe|we note|our models|our monitoring|my analysis|my observation)\b"
    r")",
    re.IGNORECASE,
)

BOILERPLATE_RE = re.compile(
    r"(?:"
    r"the highest[- ]likelihood explanation|"
    r"the most probable explanation|"
    r"protracted institutional friction|"
    r"systemic exposure|"
    r"cascading disruption|"
    r"weighs competing strategic incentives|"
    r"highlights ongoing friction|"
    r"underscores the fragility|"
    r"signals a new era"
    r")",
    re.IGNORECASE,
)

DASH_RE = re.compile(r"[\u2014\u2013]")
EMOJI_RE = re.compile(r"[\U0001F300-\U0001FAFF\u2600-\u27BF]")
COORD_CITE_RE = re.compile(r"\[(88\.[0-9A-Z]+\.\d{2}\.\d(?:-\d{2})?)\]")

AU_SPELLING_MAP: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"\banalyze(d|s)?\b"), r"analyse\1"),
    (re.compile(r"\banalyzing\b"), "analysing"),
    (re.compile(r"\bbehavior(s|al)?\b"), r"behaviour\1"),
    (re.compile(r"\bcivilization(s|al)?\b"), r"civilisation\1"),
    (re.compile(r"\bprioritiz(e|ed|es|ing|ation|ations)\b"), r"prioritis\1"),
    (re.compile(r"\bsynthesiz(e|ed|es|ing|ation|ations)\b"), r"synthesis\1"),
    (re.compile(r"\bstabiliz(e|ed|es|ing|ation|ations)\b"), r"stabilis\1"),
    (re.compile(r"\butiliz(e|ed|es|ing|ation|ations)\b"), r"utilis\1"),
    (re.compile(r"\bmoderniz(e|ed|es|ing|ation|ations)\b"), r"modernis\1"),
    (re.compile(r"\bcharacteriz(e|ed|es|ing|ation|ations)\b"), r"characteris\1"),
    (re.compile(r"\bpolariz(e|ed|es|ing|ation|ations)\b"), r"polaris\1"),
    (re.compile(r"\bweaponiz(e|ed|es|ing|ation|ations)\b"), r"weaponis\1"),
    (re.compile(r"\bmobiliz(e|ed|es|ing|ation|ations)\b"), r"mobilis\1"),
    (re.compile(r"\bsubsidiz(e|ed|es|ing|ation|ations)\b"), r"subsidis\1"),
    (re.compile(r"\bmonetiz(e|ed|es|ing|ation|ations)\b"), r"monetis\1"),
    (re.compile(r"\bauthoriz(e|ed|es|ing|ation|ations)\b"), r"authoris\1"),
    (re.compile(r"\bcategoriz(e|ed|es|ing|ation|ations)\b"), r"categoris\1"),
    (re.compile(r"\bnormaliz(e|ed|es|ing|ation|ations)\b"), r"normalis\1"),
    (re.compile(r"\bdigitiz(e|ed|es|ing|ation|ations)\b"), r"digitis\1"),
    (re.compile(r"\bstandardiz(e|ed|es|ing|ation|ations)\b"), r"standardis\1"),
    (re.compile(r"\bmarginaliz(e|ed|es|ing|ation|ations)\b"), r"marginalis\1"),
    (re.compile(r"\brealiz(e|ed|es|ing|ation|ations)\b"), r"realis\1"),
    (re.compile(r"\brecogniz(e|ed|es|ing|ation|ations)\b"), r"recognis\1"),
    (re.compile(r"\bglobalization\b"), "globalisation"),
    (re.compile(r"\bneighbor(s|ed|ing|hood|hoods)?\b"), r"neighbour\1"),
    (re.compile(r"\bcolor(s|ed|ing)?\b"), r"colour\1"),
    (re.compile(r"\bfavor(s|ed|ing|able)?\b"), r"favour\1"),
]


def load_dotenv(env_path: Path) -> None:
    """Load simple KEY=VALUE lines from .env if present (without overriding existing env)."""
    if not env_path.exists():
        return
    for raw in env_path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


def _resolve_thinking_level(model_name: str, thinking_level: str | None) -> str | None:
    """Return a valid thinking_level for model_name (coercing MINIMAL -> LOW on gemini-4-*)."""
    if not thinking_level or model_name not in THINKING_LEVEL_MODELS:
        return None
    level = thinking_level.strip().upper()
    if level == "MINIMAL" and model_name.startswith(NO_MINIMAL_THINKING_PREFIXES):
        return "LOW"
    return level


def _build_model_config(
    types_mod: Any,
    model_name: str,
    *,
    thinking_level: str | None = THINKING_LEVEL,
) -> tuple[Any, str | None]:
    """Construct a Gemini 4 / Helium compatible GenerateContentConfig (no sampling params)."""
    kwargs: dict[str, Any] = {
        "system_instruction": SYSTEM_INSTRUCTION,
    }
    resolved_level = _resolve_thinking_level(model_name, thinking_level)
    if resolved_level:
        kwargs["thinking_config"] = types_mod.ThinkingConfig(thinking_level=resolved_level)
    return types_mod.GenerateContentConfig(**kwargs), resolved_level


def is_transient_api_error(exc: Exception) -> bool:
    """Detect rate limits (429), timeouts, and transient 5xx responses while failing over on daily quotas/4xx."""
    msg = str(exc).lower()
    non_transient = (
        "400 ",
        "401 ",
        "403 ",
        "404 ",
        "invalid_argument",
        "permission_denied",
        "not_found",
        "unauthenticated",
        "api_key_invalid",
        "paid plan",
        "limit: 0",
        "per day",
        "perday",
        "daily limit",
    )
    if any(m in msg for m in non_transient):
        return False

    markers = (
        "429",
        "rate limit",
        "resource_exhausted",
        "quota",
        "500",
        "502",
        "503",
        "504",
        "529",
        "unavailable",
        "high demand",
        "deadline",
        "timed out",
        "timeout",
        "overloaded",
        "connection reset",
        "temporarily",
    )
    return any(m in msg for m in markers)


def collapse_inference_tags(text: str) -> str:
    """Ensure Paragraph 2 starts once with `[Inference] ` and has no duplicate/mid-paragraph markers."""
    paras = [p.strip() for p in re.split(r"\n\s*\n", text.strip()) if p.strip()]
    if not paras:
        return ""
    cleaned_paras: list[str] = []
    for idx, para in enumerate(paras):
        no_tags = re.sub(r"\s*\[Inference\]\s*", " ", para, flags=re.IGNORECASE).strip()
        no_tags = re.sub(r" {2,}", " ", no_tags)
        if idx == 1:
            cleaned_paras.append(f"[Inference] {no_tags}")
        else:
            cleaned_paras.append(no_tags)
    return "\n\n".join(cleaned_paras)


def sanitise_body(text: str) -> str:
    """Normalise dashes, strip markdown wrappers/emojis, apply AU spelling, and enforce single [Inference]."""
    cleaned = text.strip()
    cleaned = re.sub(r"^```[a-zA-Z]*\s*", "", cleaned)
    cleaned = re.sub(r"\s*```$", "", cleaned)
    # Strip accidental headline or Verified Signals lines if the model included them
    cleaned = re.sub(r"(?im)^Headline\s*:.*\n+", "", cleaned)
    cleaned = re.split(r"(?im)\n+Verified Signals\s*:", cleaned, maxsplit=1)[0]
    cleaned = re.sub(r"\*\*(.+?)\*\*", r"\1", cleaned)
    cleaned = cleaned.replace("\u2014", ", ").replace("\u2013", "-")
    cleaned = EMOJI_RE.sub("", cleaned)
    for pattern, replacement in AU_SPELLING_MAP:
        cleaned = pattern.sub(replacement, cleaned)
    cleaned = re.sub(r"[ \t]{2,}", " ", cleaned)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    cleaned = collapse_inference_tags(cleaned)
    return cleaned.strip()


def validate_rewritten_body(entry: dict[str, Any], original_body: str, candidate: str) -> list[str]:
    """Check rewritten body against Directive 88-Alpha clinical voice and audit_archive rules."""
    issues: list[str] = []
    paras = [p.strip() for p in re.split(r"\n\s*\n", candidate.strip()) if p.strip()]
    if len(paras) != 2:
        issues.append(f"Expected exactly 2 paragraphs, got {len(paras)}.")
        return issues

    p1, p2 = paras[0], paras[1]
    if p1.startswith("[Inference]") or "[Inference]" in p1:
        issues.append("Paragraph 1 must not contain [Inference].")
    if not p2.startswith("[Inference] "):
        issues.append("Paragraph 2 must start with '[Inference] '.")
    if candidate.count("[Inference]") != 1:
        issues.append(f"Expected exactly 1 [Inference] marker, found {candidate.count('[Inference]')}.")
    if DASH_RE.search(candidate):
        issues.append("Contains forbidden em-dash or en-dash.")
    if EMOJI_RE.search(candidate):
        issues.append("Contains forbidden emoji.")

    scifi_hit = FORBIDDEN_SCIFI_RE.search(candidate)
    if scifi_hit:
        issues.append(f"Contains forbidden sci-fi lexicon: {scifi_hit.group(0)!r}.")

    fp_hit = FIRST_PERSON_RE.search(candidate)
    if fp_hit:
        issues.append(f"Contains first-person narrator phrasing: {fp_hit.group(0)!r}.")

    bp_hit = BOILERPLATE_RE.search(candidate)
    if bp_hit:
        issues.append(f"Contains banned boilerplate phrase: {bp_hit.group(0)!r}.")

    kind = str(entry.get("kind", "historical"))
    if kind == "historical":
        if len(p1.split()) < 35:
            issues.append(f"Paragraph 1 too short ({len(p1.split())} words; min 35).")
        if len(p2.split()) < 25:
            issues.append(f"Paragraph 2 too short ({len(p2.split())} words; min 25).")
        signals = entry.get("signals") or []
        outlets = [str(s.get("outlet", "")).strip() for s in signals if isinstance(s, dict) and s.get("outlet")]
        if outlets:
            p1_lower = p1.lower()
            has_outlet = any(
                o.lower() in p1_lower or o.lower().removeprefix("the ").strip() in p1_lower
                for o in outlets
            )
            if not has_outlet:
                issues.append(f"Paragraph 1 must name at least one corroborating outlet from {outlets}.")
    elif kind == "internal_log":
        if len(candidate.split()) < 75:
            issues.append(f"Internal log too short ({len(candidate.split())} words; min 75).")
        orig_cites = COORD_CITE_RE.findall(original_body)
        if orig_cites:
            new_cites = set(COORD_CITE_RE.findall(candidate))
            kept = [c for c in orig_cites if c in new_cites]
            if len(set(kept)) < min(2, len(set(orig_cites))):
                issues.append(f"Internal log dropped required coordinate citations from {orig_cites}.")

    return issues


def build_entry_prompt(epoch_title: str, entry: dict[str, Any]) -> str:
    """Build the per-entry rewrite prompt preserving all metadata context."""
    kind = str(entry.get("kind", "historical"))
    signals = entry.get("signals") or []
    outlets = [str(s.get("outlet", "")).strip() for s in signals if isinstance(s, dict) and s.get("outlet")]
    orig_body = str(entry.get("body", "")).strip()
    orig_cites = COORD_CITE_RE.findall(orig_body)

    extra_constraints: list[str] = []
    if kind == "historical":
        extra_constraints.append(
            "Target length: 100 to 155 words total across the two paragraphs (Paragraph 1 at least 40 words, Paragraph 2 at least 30 words)."
        )
        if outlets:
            extra_constraints.append(
                f"Paragraph 1 MUST explicitly name at least one (ideally all) of these corroborating outlets: {', '.join(outlets)}."
            )
    elif kind == "internal_log":
        extra_constraints.append(
            "This is a quarterly Observer Internal Log synthesis. Target length: 90 to 145 words total across the two paragraphs."
        )
        if orig_cites:
            extra_constraints.append(
                f"Preserve these exact bracketed archive coordinate citations in Paragraph 1 verbatim: {', '.join(f'[{c}]' for c in orig_cites)}."
            )
    elif kind == "protocol":
        extra_constraints.append(
            "This is a 2019 founding baseline note. Rewrite it into plain institutional Australian English describing the baseline analytical scope in Paragraph 1 and the structural rationale starting with `[Inference] ` in Paragraph 2 (90 to 140 words total), completely removing all sci-fi lore, alien persona, and first-person pronouns."
        )

    constraints_text = "\n".join(f"- {c}" for c in extra_constraints)

    return f"""Rewrite the following historical archive entry body so it strictly matches the Directive 88-Alpha December 2026+ clinical standard.

Entry Metadata (for context only - DO NOT output metadata, headlines, or Verified Signals):
- ID: {entry.get('id', '')}
- Kind: {kind}
- Epoch: {epoch_title}
- Date: {entry.get('date_range') or entry.get('date', '')}
- Title: {entry.get('title', '')}

Entry-Specific Requirements:
{constraints_text}

Original Body:
{orig_body}

Return ONLY the rewritten two-paragraph body text."""


def rewrite_with_gemini(
    client: Any,
    types_mod: Any,
    models: list[str],
    epoch_title: str,
    entry: dict[str, Any],
    max_retries: int = 4,
    base_backoff: float = 5.0,
) -> tuple[str, str]:
    """Call Gemini with exponential backoff on rate limits and 1 validation-correction retry."""
    prompt = build_entry_prompt(epoch_title, entry)
    orig_body = str(entry.get("body", "")).strip()

    last_error: Exception | None = None
    for idx_m, model_name in enumerate(models):
        config, resolved_level = _build_model_config(types_mod, model_name)
        level_tag = resolved_level or "default"
        has_fallback = idx_m < len(models) - 1
        model_attempts = 1 if has_fallback else max_retries
        for attempt in range(1, model_attempts + 1):
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=prompt,
                    config=config,
                )
                raw = (getattr(response, "text", None) or "").strip()
                if not raw:
                    raise RuntimeError(f"Model {model_name} returned an empty response.")
                candidate = sanitise_body(raw)
                issues = validate_rewritten_body(entry, orig_body, candidate)
                if issues:
                    correction_prompt = (
                        f"{prompt}\n\n"
                        f"CORRECTION REQUIRED:\n"
                        f"Your previous draft failed these validation checks:\n"
                        + "\n".join(f"- {msg}" for msg in issues)
                        + f"\n\nPrevious draft:\n---\n{candidate}\n---\n"
                        f"Fix every issue above and return ONLY the corrected two-paragraph body text."
                    )
                    fix_resp = client.models.generate_content(
                        model=model_name,
                        contents=correction_prompt,
                        config=config,
                    )
                    fix_raw = (getattr(fix_resp, "text", None) or "").strip()
                    if fix_raw:
                        fixed = sanitise_body(fix_raw)
                        fixed_issues = validate_rewritten_body(entry, orig_body, fixed)
                        if not fixed_issues or len(fixed_issues) < len(issues):
                            candidate = fixed
                            issues = fixed_issues
                if issues:
                    raise RuntimeError(f"Validation failed after correction retry: {'; '.join(issues)}")
                return candidate, f"{model_name} (thinking_level={level_tag})"
            except Exception as exc:
                last_error = exc
                if attempt < model_attempts and is_transient_api_error(exc):
                    sleep_s = base_backoff * (2 ** (attempt - 1)) + random.uniform(0.5, 2.0)
                    print(
                        f"[WARN] {entry.get('id')} transient error on {model_name} (thinking_level={level_tag}, "
                        f"attempt {attempt}/{model_attempts}): {exc}. Backing off {sleep_s:.1f}s...",
                        file=sys.stderr,
                    )
                    time.sleep(sleep_s)
                    continue
                print(
                    f"[WARN] {entry.get('id')} failed on {model_name} (thinking_level={level_tag}, "
                    f"attempt {attempt}/{model_attempts}): {exc}",
                    file=sys.stderr,
                )
                break
        if has_fallback:
            print(
                f"[WARN] Falling back from {model_name} to {models[idx_m + 1]} for {entry.get('id')} "
                f"(trigger: {type(last_error).__name__}: {last_error})",
                file=sys.stderr,
            )

    raise RuntimeError(f"All Gemini models failed for {entry.get('id')}: {last_error}") from last_error


def discover_eligible_files(historical_dir: Path, year_filter: int | None = None) -> list[tuple[Path, dict[str, Any]]]:
    """Load ONLY 2019-2025 historical JSON archive files (never touches 2026+ files)."""
    eligible: list[tuple[Path, dict[str, Any]]] = []
    for path in sorted(historical_dir.glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        year = int(data.get("year", 0))
        if not (MIN_TARGET_YEAR <= year <= MAX_TARGET_YEAR):
            continue
        if year_filter is not None and year != year_filter:
            continue
        eligible.append((path, data))
    return eligible


def load_resume_state(state_path: Path) -> dict[str, Any]:
    """Load local resume tracking state."""
    if not state_path.exists():
        return {"completed_ids": [], "updated_at": ""}
    try:
        data = json.loads(state_path.read_text(encoding="utf-8"))
        if isinstance(data, dict) and isinstance(data.get("completed_ids"), list):
            return data
    except Exception:
        pass
    return {"completed_ids": [], "updated_at": ""}


def save_resume_state(state_path: Path, completed_ids: set[str]) -> None:
    """Atomically save completed entry IDs to the local resume state file."""
    state_path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "completed_ids": sorted(completed_ids),
        "count": len(completed_ids),
        "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    tmp = state_path.with_suffix(state_path.suffix + ".tmp")
    tmp.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    tmp.replace(state_path)


def atomic_write_json(path: Path, data: dict[str, Any]) -> None:
    """Atomically write updated historical JSON archive preserving clean 2-space formatting."""
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    tmp.replace(path)


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Standardise 2019-2025 Directive 88-Alpha historical entries to match the Dec 2026+ live voice."
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print before/after output to stdout without modifying any archive or state files.",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        metavar="N",
        help="Process only the first N eligible historical entries.",
    )
    parser.add_argument(
        "--resume",
        action="store_true",
        help="Skip entry IDs already recorded in the local resume state file and persist progress after each entry.",
    )
    parser.add_argument(
        "--state-file",
        type=Path,
        default=DEFAULT_STATE_FILE,
        help=f"Path to local resume state JSON (default: {DEFAULT_STATE_FILE}).",
    )
    parser.add_argument(
        "--year",
        type=int,
        default=None,
        help="Optional single target year within 2019-2025.",
    )
    parser.add_argument(
        "--skip-protocol",
        action="store_true",
        help="Skip 2019 kind='protocol' founding entries and only rewrite 2020-2025 historical/internal_log entries.",
    )
    parser.add_argument(
        "--model",
        type=str,
        default=None,
        help=(
            f"Override primary Gemini model "
            f"(default: {PRIMARY_MODEL}, fallbacks: {FALLBACK_MODEL}, {SECONDARY_FALLBACK_MODEL})."
        ),
    )
    parser.add_argument(
        "--delay",
        type=float,
        default=0.5,
        help="Seconds to pause between API calls to reduce rate-limit pressure (default: 0.5).",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(sys.argv[1:] if argv is None else argv)
    load_dotenv(BASE_DIR / ".env")

    if args.year is not None and not (MIN_TARGET_YEAR <= args.year <= MAX_TARGET_YEAR):
        print(
            f"[ERROR] --year must be between {MIN_TARGET_YEAR} and {MAX_TARGET_YEAR} "
            "(2026+ entries are never modified by this script).",
            file=sys.stderr,
        )
        return 2

    if args.limit is not None and args.limit <= 0:
        print("[ERROR] --limit must be a positive integer.", file=sys.stderr)
        return 2

    files = discover_eligible_files(HISTORICAL_DIR, year_filter=args.year)
    if not files:
        print("[INFO] No eligible 2019-2025 historical archive files found.")
        return 0

    completed_ids: set[str] = set()
    if args.resume:
        state = load_resume_state(args.state_file)
        completed_ids = set(state.get("completed_ids", []))
        print(f"[INFO] Resume enabled: {len(completed_ids)} completed ID(s) loaded from {args.state_file}")

    # Collect eligible entry work items strictly in chronological file order
    work_items: list[tuple[Path, dict[str, Any], dict[str, Any]]] = []
    skipped_glossary = 0
    skipped_resume = 0
    for path, data in files:
        for entry in data.get("entries", []):
            eid = str(entry.get("id", ""))
            kind = str(entry.get("kind", "historical"))
            if eid in GLOSSARY_ENTRY_IDS:
                skipped_glossary += 1
                continue
            if args.skip_protocol and kind == "protocol":
                continue
            if args.resume and eid in completed_ids:
                skipped_resume += 1
                continue
            work_items.append((path, data, entry))

    total_eligible = len(work_items)
    if args.limit is not None:
        work_items = work_items[: args.limit]

    print(
        f"[INFO] Eligible 2019-2025 entries: {total_eligible} "
        f"(queued: {len(work_items)}, skipped glossary: {skipped_glossary}, skipped resumed: {skipped_resume})"
    )
    if not work_items:
        print("[INFO] Nothing to process.")
        return 0

    api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not api_key:
        print(
            "[ERROR] GEMINI_API_KEY (or GOOGLE_API_KEY) is not set in the environment or .env. "
            "Export an API key before running standardise_archive.py.",
            file=sys.stderr,
        )
        return 1

    try:
        from google import genai
        from google.genai import types
    except ImportError:
        print(
            "[ERROR] The 'google-genai' package is not installed. "
            "Install dependencies with: pip install -r requirements.txt",
            file=sys.stderr,
        )
        return 1

    client = genai.Client(http_options=types.HttpOptions(timeout=GEMINI_TIMEOUT_MS))
    primary = args.model or PRIMARY_MODEL
    models: list[str] = []
    for candidate in (primary, FALLBACK_MODEL, SECONDARY_FALLBACK_MODEL):
        name = (candidate or "").strip()
        if name and name not in models:
            models.append(name)

    processed = 0
    failed = 0
    consecutive_fallbacks = 0
    modified_files: set[Path] = set()

    for idx, (path, file_data, entry) in enumerate(work_items, start=1):
        eid = str(entry.get("id", ""))
        title = str(entry.get("title", ""))
        epoch_title = str(file_data.get("epoch_title", ""))
        before_body = str(entry.get("body", "")).strip()

        print(f"\n[{idx}/{len(work_items)}] {path.name} :: {eid} ({entry.get('date', '')}) - {title}", flush=True)
        try:
            after_body, used_model = rewrite_with_gemini(
                client=client,
                types_mod=types,
                models=models,
                epoch_title=epoch_title,
                entry=entry,
            )
        except Exception as exc:
            failed += 1
            print(f"[ERROR] Skipping {eid}: {exc}", file=sys.stderr, flush=True)
            continue

        if len(models) > 1:
            if not used_model.startswith(models[0]):
                consecutive_fallbacks += 1
                if consecutive_fallbacks >= 2:
                    dropped = models[0]
                    models = models[1:]
                    consecutive_fallbacks = 0
                    print(
                        f"[INFO] Primary model {dropped} failed over twice consecutively; "
                        f"switching to {models[0]} for remaining entries.",
                        file=sys.stderr,
                        flush=True,
                    )
            else:
                consecutive_fallbacks = 0

        processed += 1
        if args.dry_run:
            print(f"--- BEFORE ({eid}) ---")
            print(before_body)
            print(f"\n--- AFTER ({eid} | model={used_model}) ---")
            print(after_body)
            print("=" * 72)
        else:
            # Update ONLY `body`; all other keys on entry and file_data remain verbatim
            entry["body"] = after_body
            atomic_write_json(path, file_data)
            modified_files.add(path)
            completed_ids.add(eid)
            if args.resume:
                save_resume_state(args.state_file, completed_ids)
            print(f"[OK] Updated {eid} in {path.name} (model={used_model})")

        if args.delay > 0 and idx < len(work_items):
            time.sleep(args.delay)

    mode = "DRY-RUN" if args.dry_run else "WRITE"
    print(
        f"\n[SUMMARY] mode={mode} processed={processed} failed={failed} "
        f"files_modified={len(modified_files)}"
    )
    if not args.dry_run and modified_files:
        print(
            "[NEXT] Run `python3 scripts/audit_archive.py --strict --report` "
            "and `python3 agent.py --render-only` to validate and rebuild site/."
        )
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
