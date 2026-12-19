#!/usr/bin/env python3
"""Capped, read-only benchmark comparing gemini-helium vs gemini-4-hydrogen.

Hard cap: 6 total Gemini API calls:
  - 2 real existing RSS synthesis clusters x (gemini-helium @ MEDIUM, gemini-4-hydrogen @ MEDIUM) = 4 calls
  - 1 real existing Directorate Briefing Pass 2 x (gemini-helium @ HIGH, gemini-4-hydrogen @ HIGH) = 2 calls

Safety guarantees:
  - Never prints API keys.
  - Never modifies live archive files or site/ outputs.
  - Writes benchmark artefacts exclusively to /tmp/d88_model_bench/ (or --out-dir).
  - Fails fast on missing/invalid API key without retrying.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import agent  # noqa: E402
import synthesise_directorate as sd  # noqa: E402

MAX_API_CALLS = 6
DEFAULT_OUT_DIR = Path("/tmp/d88_model_bench")
DRY_TEST_TIMEOUT_MS = 180_000
MAX_TRANSIENT_RETRIES = 2
BASE_BACKOFF_SECONDS = 8

# Paid-tier USD rates per 1M tokens (same rate card for Helium & Hydrogen).
INPUT_USD_PER_1M = 1.50
CACHED_INPUT_USD_PER_1M = 0.075
OUTPUT_USD_PER_1M = 7.50

BANNED_SCIFI_RE = re.compile(
    r"\b(?:bipeds?|primary shells?|synthetic mirrors?|digital caves?|kinetic stall(?:ing|s)?|"
    r"global nervous system|agentic delegates?|hardened hives?|sol-3|anomaly-19)\b",
    re.IGNORECASE,
)
BANNED_BOILERPLATE_RE = re.compile(
    r"the highest[- ]likelihood explanation|the most probable explanation|"
    r"protracted institutional friction|systemic exposure|cascading disruption|"
    r"weighs competing strategic incentives|highlights ongoing friction",
    re.IGNORECASE,
)
DASH_RE = re.compile(r"[\u2014\u2013]")
EMOJI_RE = re.compile(r"[\U0001F300-\U0001FAFF\u2600-\u27BF]")
US_SPELLING_RE = re.compile(
    r"\b(?:analyz(?:e|ed|es|ing)|behavior(?:al|s)?|civilization(?:s)?|"
    r"prioritiz(?:e|ed|es|ing)|synthesiz(?:e|ed|es|ing)|stabiliz(?:e|ed|es|ing)|"
    r"polariz(?:e|ed|es|ing)|characteriz(?:e|ed|es|ing))\b",
    re.IGNORECASE,
)
URL_RE = re.compile(r"https?://[^\s)\]>\"']+")
NUMBER_RE = re.compile(r"\b\d+(?:[.,]\d+)?%?\b")


def estimate_cost_usd(
    input_tokens: int,
    cached_tokens: int,
    thinking_tokens: int,
    output_tokens: int,
) -> float:
    uncached_in = max(0, input_tokens - cached_tokens)
    billed_out = max(0, output_tokens) + max(0, thinking_tokens)
    return (
        (uncached_in / 1_000_000.0) * INPUT_USD_PER_1M
        + (max(0, cached_tokens) / 1_000_000.0) * CACHED_INPUT_USD_PER_1M
        + (billed_out / 1_000_000.0) * OUTPUT_USD_PER_1M
    )


def load_real_rss_cases(utc_now: datetime) -> list[dict[str, Any]]:
    """Build 2 deterministic RSS synthesis inputs from real recent live archive logs."""
    state = agent.load_state(agent.STATE_PATH)
    live_entries = agent.load_all_live_intercepts(
        agent.LOGS_DIR,
        state,
        current_date_iso=utc_now.strftime("%Y-%m-%d"),
    )
    # Pick 2 distinct recent entries that have >= 2 verified signals for multi-source synthesis.
    multi_source = [e for e in reversed(live_entries) if len(e.get("signals") or []) >= 2]
    chosen = multi_source[:2]
    if len(chosen) < 2:
        chosen = list(reversed(live_entries))[:2]
    if len(chosen) < 2:
        raise RuntimeError("Need at least 2 existing live intercept logs in src/content/logs/.")

    cases: list[dict[str, Any]] = []
    for idx, entry in enumerate(chosen, start=1):
        signals: list[dict[str, str]] = []
        raw_body = str(entry.get("body", ""))
        first_para = raw_body.split("\n\n")[0].strip() if raw_body else ""
        title = str(entry.get("title", "")).strip()
        date_str = str(entry.get("date", "")).strip()
        for sig in entry.get("signals") or []:
            outlet = str(sig.get("outlet", "Wire")).strip()
            url = str(sig.get("url", "")).strip()
            if not url:
                continue
            signals.append(
                {
                    "source": outlet,
                    "title": title,
                    "link": url,
                    "published": date_str,
                    "summary": first_para[:280],
                }
            )
        # Empty recent_intercepts so novelty gate synthesises the target cluster instead of SKIPping.
        isolated_state = {
            "current_epoch": state.get("current_epoch", "Epoch VII"),
            "current_quarter": state.get("current_quarter", "2026.Q4"),
            "recent_intercepts": [],
            "recent_urls": [],
        }
        prompt = agent.build_prompt(signals, isolated_state, utc_now)
        cases.append(
            {
                "case_id": f"rss_cluster_{idx}",
                "kind": "rss",
                "source_entry_id": entry.get("id", ""),
                "thinking_level": "MEDIUM",
                "system_instruction": agent.load_protocol(agent.PROTOCOL_PATH),
                "prompt": prompt,
                "source_text": prompt,
                "allowed_urls": {s["link"] for s in signals},
                "json_mode": False,
            }
        )
    return cases


def load_real_directorate_case(utc_now: datetime) -> dict[str, Any]:
    """Build 1 real Directorate Briefing Pass 2 input from the latest existing dossier."""
    briefing_files = sorted(agent.DIRECTORATE_DIR.glob("DIR-*.json"))
    if not briefing_files:
        raise RuntimeError(f"No existing Directorate briefings found in {agent.DIRECTORATE_DIR}.")
    latest_path = briefing_files[-1]
    dossier = json.loads(latest_path.read_text(encoding="utf-8"))
    cycle_raw = str(dossier.get("cycle", "")).replace("Cycle ", "").strip()
    bid = str(dossier.get("briefingId", latest_path.stem))
    title = str(dossier.get("title", "")).strip()
    thesis = str(dossier.get("thesis", "")).strip()
    cited_ids = [str(cid) for cid in (dossier.get("citedLogs") or [])]

    logs = sd.load_field_logs_for_cycle(cycle_raw, utc_now)
    drift_index, metrics = sd.compute_monthly_metrics(cycle_raw, logs)
    log_by_id = {str(log["id"]): log for log in logs}
    selected_logs = [log_by_id[cid] for cid in cited_ids if cid in log_by_id]
    if len(selected_logs) < sd.MIN_CITED_LOGS:
        selected_logs = logs[: sd.MIN_CITED_LOGS]

    prompt = sd.build_pass2_prompt(
        cycle_raw,
        bid,
        title,
        thesis,
        selected_logs,
        drift_index,
        metrics,
    )
    return {
        "case_id": f"directorate_{cycle_raw}",
        "kind": "directorate",
        "source_entry_id": bid,
        "thinking_level": "HIGH",
        "system_instruction": sd.DIRECTORATE_SYSTEM_PROMPT,
        "prompt": prompt,
        "source_text": prompt,
        "fallback_title": title,
        "fallback_thesis": thesis,
        "json_mode": True,
    }


def check_tone_and_schema(case: dict[str, Any], raw_text: str) -> tuple[bool, list[str], list[str]]:
    """Validate output schema, Observer Unit 11-Gamma tone rules, and factual grounding."""
    tone_issues: list[str] = []
    grounding_flags: list[str] = []

    if case["kind"] == "rss":
        cleaned = agent.sanitise_output(raw_text)
        if agent.parse_skip_response(cleaned):
            schema_ok = False
            tone_issues.append("unexpected_skip")
            prose_for_checks = cleaned
        else:
            has_headline = bool(re.match(r"^Headline:\s+\S+", cleaned))
            body_part, cited_sigs = agent.split_body_and_signals(cleaned)
            body_no_hl = re.sub(r"^Headline:[^\n]*\n+", "", body_part).strip()
            paras = [p.strip() for p in re.split(r"\n\s*\n", body_no_hl) if p.strip()]
            has_two_paras = len(paras) == 2
            has_single_inf = has_two_paras and paras[1].startswith("[Inference] ") and paras[1].count("[Inference]") == 1
            merge_flag = agent._detect_merged_story(cleaned)
            if merge_flag:
                tone_issues.append(f"single_story_flag:{merge_flag}")
            schema_ok = bool(has_headline and has_two_paras and has_single_inf and cited_sigs and not merge_flag)
            prose_for_checks = body_no_hl
            # Check URL grounding strictly against supplied signals
            for url in URL_RE.findall(cleaned):
                if url not in case["allowed_urls"]:
                    grounding_flags.append(f"unseen_url:{url}")
    else:
        prose_for_checks = raw_text
        try:
            payload = sd._extract_json_object(raw_text)
            _, _, sections = sd.validate_pass2_result(
                payload,
                case["fallback_title"],
                case["fallback_thesis"],
            )
            schema_ok = True
            prose_for_checks = "\n\n".join(sections.values())
        except Exception as exc:
            schema_ok = False
            tone_issues.append(f"json_schema_error:{exc}")

    if DASH_RE.search(raw_text):
        tone_issues.append("em_or_en_dash")
    if EMOJI_RE.search(raw_text):
        tone_issues.append("emoji")
    if US_SPELLING_RE.search(prose_for_checks):
        hits = sorted(set(US_SPELLING_RE.findall(prose_for_checks)))[:4]
        tone_issues.append(f"us_spelling:{','.join(hits)}")
    if case["kind"] == "rss":
        if BANNED_SCIFI_RE.search(prose_for_checks):
            tone_issues.append("banned_scifi_lexicon")
        if BANNED_BOILERPLATE_RE.search(prose_for_checks):
            tone_issues.append("banned_boilerplate")

    # Deterministic numeric grounding check: flag numbers in output absent from supplied input text.
    source_nums = set(NUMBER_RE.findall(case["source_text"]))
    # Ignore trivial single digits / paragraph numerals and coordinate segments
    out_nums = {
        n
        for n in NUMBER_RE.findall(prose_for_checks)
        if (len(n) >= 2 or "%" in n) and n not in source_nums
    }
    if out_nums:
        grounding_flags.append(f"unseen_numbers:{','.join(sorted(out_nums)[:8])}")

    return schema_ok, tone_issues, grounding_flags


def preflight_api_key(client: Any) -> tuple[bool, str]:
    """Fail fast on invalid/missing key via a single lightweight models.get call (no retries)."""
    try:
        info = client.models.get(model="gemini-helium")
        return True, f"OK ({getattr(info, 'name', 'gemini-helium')})"
    except Exception as exc:
        return False, f"{type(exc).__name__}: {exc}"


def run_single_call(
    client: Any,
    types_mod: Any,
    case: dict[str, Any],
    model_name: str,
) -> dict[str, Any]:
    """Execute one capped Gemini call with exponential backoff on transient 503/504/529."""
    level = agent._resolve_thinking_level(model_name, case["thinking_level"]) or case["thinking_level"]
    kwargs: dict[str, Any] = {
        "system_instruction": case["system_instruction"],
        "thinking_config": types_mod.ThinkingConfig(thinking_level=level),
    }
    if case["json_mode"]:
        kwargs["response_mime_type"] = "application/json"
    config = types_mod.GenerateContentConfig(**kwargs)

    retries = 0
    http_status = 200
    raw_text = ""
    usage: Any = None
    error_msg = ""
    t0 = time.monotonic()

    for attempt in range(1, MAX_TRANSIENT_RETRIES + 2):
        try:
            resp = client.models.generate_content(
                model=model_name,
                contents=case["prompt"],
                config=config,
            )
            raw_text = (getattr(resp, "text", None) or "").strip()
            usage = getattr(resp, "usage_metadata", None)
            if not raw_text:
                raise RuntimeError("Empty response text")
            break
        except Exception as exc:
            error_msg = str(exc)
            code = getattr(exc, "code", None) or getattr(exc, "status_code", None)
            http_status = int(code) if isinstance(code, int) else 0
            if attempt <= MAX_TRANSIENT_RETRIES and agent._is_transient_model_error(exc):
                retries += 1
                wait_s = BASE_BACKOFF_SECONDS * (2 ** (attempt - 1))
                print(
                    f"[WARN] Transient error on {model_name} ({case['case_id']}): {exc}; "
                    f"retrying in {wait_s}s...",
                    file=sys.stderr,
                )
                time.sleep(wait_s)
                continue
            break

    latency_s = round(time.monotonic() - t0, 2)
    input_tokens = int(getattr(usage, "prompt_token_count", 0) or 0) if usage else 0
    cached_tokens = int(getattr(usage, "cached_content_token_count", 0) or 0) if usage else 0
    thinking_tokens = int(getattr(usage, "thoughts_token_count", 0) or 0) if usage else 0
    output_tokens = int(getattr(usage, "candidates_token_count", 0) or 0) if usage else 0

    if raw_text:
        schema_ok, tone_issues, grounding_flags = check_tone_and_schema(case, raw_text)
    else:
        schema_ok = False
        tone_issues = [f"api_error:{error_msg[:120]}"]
        grounding_flags = []

    return {
        "case_id": case["case_id"],
        "source_entry_id": case["source_entry_id"],
        "model": model_name,
        "thinking_level": level,
        "http_status": http_status if not raw_text else 200,
        "retries": retries,
        "latency_s": latency_s,
        "input_tokens": input_tokens,
        "cached_tokens": cached_tokens,
        "thinking_tokens": thinking_tokens,
        "output_tokens": output_tokens,
        "est_cost_usd": round(
            estimate_cost_usd(input_tokens, cached_tokens, thinking_tokens, output_tokens),
            6,
        ),
        "schema_valid": schema_ok,
        "tone_compliance": "PASS" if not tone_issues else "; ".join(tone_issues),
        "grounding_flags": "CLEAN" if not grounding_flags else "; ".join(grounding_flags),
        "output_text": raw_text,
    }


def format_markdown_table(rows: list[dict[str, Any]]) -> str:
    header = (
        "| Case | Model | Thinking | HTTP | Retries | Latency (s) | In Tok | Cached | Think Tok | Out Tok | Est USD | Schema | Tone | Grounding |\n"
        "| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- | --- |"
    )
    lines = [header]
    for r in rows:
        lines.append(
            f"| {r['case_id']} | `{r['model']}` | `{r['thinking_level']}` | {r['http_status']} | "
            f"{r['retries']} | {r['latency_s']:.2f} | {r['input_tokens']} | {r['cached_tokens']} | "
            f"{r['thinking_tokens']} | {r['output_tokens']} | ${r['est_cost_usd']:.5f} | "
            f"{'PASS' if r['schema_valid'] else 'FAIL'} | {r['tone_compliance']} | {r['grounding_flags']} |"
        )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Read-only 6-call benchmark comparing gemini-helium vs gemini-4-hydrogen."
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=DEFAULT_OUT_DIR,
        help=f"Temporary output directory (default: {DEFAULT_OUT_DIR}).",
    )
    parser.add_argument(
        "--check-only",
        action="store_true",
        help="Validate inputs and prompt assembly only without calling the Gemini API (0 calls).",
    )
    args = parser.parse_args(argv)

    agent.load_local_env(agent.ENV_PATH)
    utc_now = datetime.now(timezone.utc)

    rss_cases = load_real_rss_cases(utc_now)
    directorate_case = load_real_directorate_case(utc_now)
    cases = [*rss_cases, directorate_case]

    models = ("gemini-helium", "gemini-4-hydrogen")
    planned_calls = len(cases) * len(models)
    if planned_calls > MAX_API_CALLS:
        raise RuntimeError(f"Planned calls ({planned_calls}) exceed hard cap ({MAX_API_CALLS}).")

    if args.check_only:
        print(f"[CHECK] Prepared {len(cases)} real input cases ({planned_calls} capped API calls):")
        for c in cases:
            print(
                f"  - {c['case_id']} (source={c['source_entry_id']}, thinking={c['thinking_level']}, "
                f"sys_chars={len(c['system_instruction'])}, prompt_chars={len(c['prompt'])})"
            )
        return 0

    if not (os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")):
        print(
            "[ERROR] No GEMINI_API_KEY or GOOGLE_API_KEY found in environment or .env. Stopping without calls.",
            file=sys.stderr,
        )
        return 1

    try:
        from google import genai
        from google.genai import types
    except ImportError:
        print(
            "[ERROR] google-genai is not installed. Run: pip install -r requirements.txt",
            file=sys.stderr,
        )
        return 1

    client = genai.Client(http_options=types.HttpOptions(timeout=DRY_TEST_TIMEOUT_MS))
    ok, diag = preflight_api_key(client)
    if not ok:
        print(f"[ERROR] API key preflight failed ({diag}). Stopping immediately without retrying.", file=sys.stderr)
        return 1
    print(f"[INFO] Preflight passed: {diag}")

    out_dir: Path = args.out_dir
    out_dir.mkdir(parents=True, exist_ok=True)

    rows: list[dict[str, Any]] = []
    calls_made = 0
    for case in cases:
        for model_name in models:
            if calls_made >= MAX_API_CALLS:
                break
            calls_made += 1
            print(
                f"[{calls_made}/{MAX_API_CALLS}] Running {case['case_id']} on {model_name} "
                f"(thinking_level={case['thinking_level']})...",
                flush=True,
            )
            result = run_single_call(client, types, case, model_name)
            rows.append(result)
            out_file = out_dir / f"{case['case_id']}__{model_name}.txt"
            out_file.write_text(result["output_text"], encoding="utf-8")

    table_md = format_markdown_table(rows)
    (out_dir / "results.json").write_text(
        json.dumps(rows, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    (out_dir / "summary.md").write_text(table_md + "\n", encoding="utf-8")

    print("\n" + table_md)
    print(f"\n[INFO] Wrote full raw outputs and metrics to {out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
