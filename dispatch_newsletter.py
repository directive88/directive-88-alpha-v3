#!/usr/bin/env python3
"""Directive 88-Alpha automated weekly Observer Internal Log email dispatcher.

Reads active subscribers from Cloudflare D1 and dispatches the latest weekly
Observer Internal Log + top 5 intercepts from the week via Resend API.
Includes RFC 8058 one-click List-Unsubscribe headers and graceful dry-run /
unconfigured-secret handling so scheduled GitHub Actions runs never break.
"""

from __future__ import annotations

import argparse
import hashlib
import html
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parent
STATE_PATH = BASE_DIR / "state.json"
ARCHIVE_INDEX_PATH = BASE_DIR / "site" / "archive-index.json"
ENV_PATH = BASE_DIR / ".env"

SITE_URL = "https://directive88.org"
DEFAULT_FROM = "Directive 88-Alpha <dispatch@relay.directive88.org>"


def load_local_env(env_path: Path) -> None:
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


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def save_json(path: Path, data: dict[str, Any]) -> None:
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def fetch_active_subscribers(
    account_id: str,
    database_id: str,
    cf_token: str,
) -> list[dict[str, str]]:
    """Query active subscribers (including cadence preference) from Cloudflare D1 via REST API."""
    url = f"https://api.cloudflare.com/client/v4/accounts/{account_id}/d1/database/{database_id}/query"

    def _run_sql(sql: str) -> list[dict[str, Any]]:
        payload = json.dumps({"sql": sql}).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=payload,
            method="POST",
            headers={
                "Authorization": f"Bearer {cf_token}",
                "Content-Type": "application/json",
                "User-Agent": "Directive88-Alpha/1.0 (+https://directive88.org)",
            },
        )
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        if not data.get("success"):
            raise RuntimeError(f"Cloudflare D1 query failed: {data.get('errors')}")
        results = data.get("result", [])
        return results[0].get("results", []) if results else []

    try:
        rows = _run_sql(
            "SELECT email, unsubscribe_token, COALESCE(cadence, 'weekly') AS cadence "
            "FROM subscribers WHERE status = 'active' ORDER BY id ASC;"
        )
    except Exception:
        # Backwards compatibility before cadence column migration has been applied.
        rows = _run_sql(
            "SELECT email, unsubscribe_token FROM subscribers "
            "WHERE status = 'active' ORDER BY id ASC;"
        )

    subscribers: list[dict[str, str]] = []
    for row in rows:
        email = str(row.get("email", "")).strip()
        token = str(row.get("unsubscribe_token", "")).strip()
        cadence = str(row.get("cadence") or "weekly").strip().lower()
        if cadence not in ("weekly", "daily", "both"):
            cadence = "weekly"
        if email:
            subscribers.append({"email": email, "token": token, "cadence": cadence})
    return subscribers


def _load_latest_directorate_briefing() -> dict[str, Any] | None:
    """Return the newest Directorate Briefing from site/directorate-index.json if present."""
    idx_path = BASE_DIR / "site" / "directorate-index.json"
    if not idx_path.is_file():
        return None
    try:
        data = json.loads(idx_path.read_text(encoding="utf-8"))
        briefings = data.get("briefings") if isinstance(data, dict) else None
        if isinstance(briefings, list) and briefings and isinstance(briefings[0], dict):
            return briefings[0]
    except Exception:
        return None
    return None


def render_email_bodies(
    internal_log: dict[str, Any],
    week_intercepts: list[dict[str, Any]],
    unsubscribe_url: str,
    latest_briefing: dict[str, Any] | None = None,
) -> tuple[str, str, str]:
    """Build (subject, html_body, text_body) for the weekly dispatch."""
    log_id = str(internal_log.get("id", "LOG"))
    log_title = str(internal_log.get("title", "Observer Internal Log"))
    log_status = str(internal_log.get("status", "Weekly Orbital Synthesis"))
    log_range = str(internal_log.get("date_range", ""))
    log_body = str(internal_log.get("body", "")).strip()
    log_url = f"{SITE_URL}/entry/{urllib.parse.quote(log_id)}"
    current_year = datetime.now(timezone.utc).year

    if latest_briefing is None:
        latest_briefing = _load_latest_directorate_briefing()

    subject = f"Directive 88-Alpha Weekly Log [{log_id}]: {log_title}"

    paras = [p.strip() for p in log_body.split("\n\n") if p.strip()]
    html_paras: list[str] = []
    for p in paras:
        escaped = html.escape(p).replace(
            "[Inference]",
            '<span style="font-family:Consolas,\'Courier New\',monospace;color:#744210;background:#fef9eb;border:1px solid #ecd69c;padding:1px 5px;font-weight:700;">[Inference]</span>',
        )
        style = (
            "margin:0 0 14px;padding:12px 14px;background:#fefcf5;border-left:3px solid #b7791f;font-size:15px;color:#18221f;"
            if p.startswith("[Inference]")
            else "margin:0 0 14px;font-size:15px;color:#18221f;"
        )
        html_paras.append(f'<p style="{style}">{escaped}</p>')

    intercept_html_items: list[str] = []
    intercept_text_items: list[str] = []
    for item in week_intercepts[:5]:
        iid = str(item.get("id", ""))
        ititle = str(item.get("title", ""))
        idate = str(item.get("date", ""))
        iurl = f"{SITE_URL}/entry/{urllib.parse.quote(iid)}"
        intercept_html_items.append(
            f'<li style="margin:0 0 10px;">'
            f'<span style="font-family:Consolas,\'Courier New\',monospace;color:#135e46;font-size:12px;font-weight:700;">[{html.escape(iid)}]</span> '
            f'<a href="{iurl}" style="color:#0f1916;text-decoration:none;font-weight:600;">{html.escape(ititle)}</a> '
            f'<span style="color:#4a5e58;font-size:12px;">({html.escape(idate)})</span>'
            f"</li>"
        )
        intercept_text_items.append(f"- [{iid}] {ititle} ({idate})\n  {iurl}")

    intercepts_section_html = ""
    if intercept_html_items:
        intercepts_section_html = (
            '<div style="margin-top:22px;padding-top:16px;border-top:1px solid #e3ebe8;">'
            '<div style="font-size:11px;letter-spacing:0.08em;color:#1f7a5c;text-transform:uppercase;margin-bottom:10px;font-weight:700;">'
            "Top Verified Signals From This Cycle"
            "</div>"
            f'<ul style="list-style:none;padding:0;margin:0;font-size:14px;">{"".join(intercept_html_items)}</ul>'
            "</div>"
        )

    directorate_section_html = ""
    directorate_text_lines: list[str] = []
    if latest_briefing and latest_briefing.get("briefingId"):
        dbid = str(latest_briefing.get("briefingId", ""))
        dcycle = str(latest_briefing.get("cycle", dbid))
        dtitle = str(latest_briefing.get("title", dbid))
        dthesis = str(latest_briefing.get("thesis", ""))
        durl = f"{SITE_URL}/directorate/{urllib.parse.quote(dbid)}"
        directorate_section_html = (
            '<div style="margin-top:20px;padding:14px 16px;background:#f3f7f5;border:1px solid #d5dfdc;border-left:3px solid #1f7a5c;">'
            '<div style="font-size:11px;letter-spacing:0.08em;color:#1f7a5c;text-transform:uppercase;margin-bottom:4px;font-weight:700;">'
            f"Latest Directorate Briefing &middot; {html.escape(dbid)} ({html.escape(dcycle)})"
            "</div>"
            f'<div style="font-size:15px;font-weight:700;color:#0f1916;margin-bottom:6px;">'
            f'<a href="{durl}" style="color:#0f1916;text-decoration:none;">{html.escape(dtitle)}</a></div>'
            f'<p style="margin:0 0 8px;font-size:13px;color:#33453f;">{html.escape(dthesis)}</p>'
            f'<a href="{durl}" style="font-size:12px;font-weight:700;color:#135e46;text-decoration:none;">Read Full Dossier &rarr;</a>'
            "</div>"
        )
        directorate_text_lines = [
            "",
            f"Latest Directorate Briefing [{dbid} - {dcycle}]:",
            dtitle,
            dthesis,
            f"Read dossier: {durl}",
        ]

    html_body = f"""<!DOCTYPE html>
<html lang="en-AU">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>{html.escape(subject)}</title>
</head>
<body style="margin:0;padding:24px 16px;background:#f6f8f7;color:#18221f;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;line-height:1.6;">
  <div style="max-width:620px;margin:0 auto;background:#ffffff;border:1px solid #d5dfdc;border-top:3px solid #1f7a5c;padding:28px;">
    <div style="font-size:12px;letter-spacing:0.08em;color:#1f7a5c;text-transform:uppercase;font-weight:700;margin-bottom:6px;">
      Directive 88-Alpha · Weekly Observer Internal Log
    </div>
    <div style="font-family:Consolas,'Courier New',monospace;font-size:12px;color:#4a5e58;margin-bottom:14px;">
      [{html.escape(log_id)}] &middot; Status: {html.escape(log_status)} &middot; {html.escape(log_range)}
    </div>
    <h1 style="margin:0 0 16px;font-size:21px;line-height:1.3;color:#0f1916;">{html.escape(log_title)}</h1>
    {"".join(html_paras)}
    <div style="margin:20px 0 8px;">
      <a href="{log_url}" style="display:inline-block;background:#1f7a5c;color:#ffffff;padding:10px 16px;text-decoration:none;font-size:13px;font-weight:600;border-radius:4px;">
        Read Log in Archive
      </a>
      <a href="{SITE_URL}/directorate" style="display:inline-block;margin-left:8px;background:#ffffff;color:#135e46;border:1px solid #bcd0ca;padding:9px 15px;text-decoration:none;font-size:13px;font-weight:600;border-radius:4px;">
        Directorate Briefings
      </a>
    </div>
    {intercepts_section_html}
    {directorate_section_html}
    <hr style="border:none;border-top:1px solid #e3ebe8;margin:22px 0 14px;">
    <p style="margin:0 0 6px;font-size:12px;color:#4a5e58;">
      You are receiving this weekly dispatch because you subscribed at <a href="{SITE_URL}/" style="color:#135e46;">directive88.org</a>.
    </p>
    <p style="margin:0;font-size:12px;color:#4a5e58;">
      &copy; {current_year} Directive 88-Alpha &middot;
      <a href="{SITE_URL}/directorate" style="color:#135e46;">Directorate</a> &middot;
      <a href="{SITE_URL}/rss" style="color:#135e46;">RSS 2.0 Feed</a> &middot;
      <a href="{html.escape(unsubscribe_url, quote=True)}" style="color:#4a5e58;">Unsubscribe with one click</a>
    </p>
  </div>
</body>
</html>"""

    text_parts = [
        "Directive 88-Alpha: Weekly Observer Internal Log",
        f"[{log_id}] Status: {log_status} | {log_range}",
        log_title,
        "",
        log_body,
        "",
        f"Read in archive: {log_url}",
    ]
    if intercept_text_items:
        text_parts.extend(["", "Top Verified Signals From This Cycle:", *intercept_text_items])
    if directorate_text_lines:
        text_parts.extend(directorate_text_lines)
    text_parts.extend(
        [
            "",
            f"Full archive: {SITE_URL}/",
            f"Directorate Briefings: {SITE_URL}/directorate",
            f"You are receiving this weekly dispatch because you subscribed at {SITE_URL}/.",
            f"Unsubscribe: {unsubscribe_url}",
        ]
    )
    return subject, html_body, "\n".join(text_parts)


RESEND_BATCH_MAX = 100
RESEND_CHUNK_PAUSE_SEC = 0.65
RESEND_MAX_RETRIES = 4


def recipient_week_hash(week_key: str, email: str) -> str:
    """Privacy-safe opaque recipient token (no raw email stored in git state.json)."""
    raw = f"d88-v1:{week_key}:{email.strip().lower()}".encode("utf-8")
    return hashlib.sha256(raw).hexdigest()[:16]


def build_resend_message(
    from_address: str,
    to_email: str,
    subject: str,
    html_body: str,
    text_body: str,
    unsubscribe_url: str,
    reply_to: str = "",
) -> dict[str, Any]:
    msg: dict[str, Any] = {
        "from": from_address,
        "to": [to_email],
        "subject": subject,
        "html": html_body,
        "text": text_body,
        "headers": {
            "List-Unsubscribe": f"<{unsubscribe_url}>",
            "List-Unsubscribe-Post": "List-Unsubscribe=One-Click",
        },
    }
    if reply_to:
        msg["reply_to"] = reply_to
    return msg


def send_batch_via_resend(
    api_key: str,
    messages: list[dict[str, Any]],
    idempotency_key: str,
) -> None:
    """Send 1..100 personalised emails via Resend Batch API with 429/5xx retry backoff."""
    if not messages:
        return
    if len(messages) == 1:
        url = "https://api.resend.com/emails"
        payload = json.dumps(messages[0]).encode("utf-8")
    else:
        url = "https://api.resend.com/emails/batch"
        payload = json.dumps(messages).encode("utf-8")

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "User-Agent": "Directive88-Alpha/1.0 (+https://directive88.org)",
        "Idempotency-Key": idempotency_key[:256],
    }

    for attempt in range(1, RESEND_MAX_RETRIES + 1):
        req = urllib.request.Request(url, data=payload, method="POST", headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                if resp.status < 300:
                    return
                raise RuntimeError(f"Resend returned HTTP {resp.status}")
        except urllib.error.HTTPError as exc:
            err_body = ""
            try:
                err_body = exc.read().decode("utf-8", errors="replace").strip()
            except Exception:
                pass
            retryable = exc.code in (429, 500, 502, 503, 504)
            if retryable and attempt < RESEND_MAX_RETRIES:
                retry_after = exc.headers.get("Retry-After") if exc.headers else None
                try:
                    wait_sec = float(retry_after) if retry_after else (1.5 * (2 ** (attempt - 1)))
                except ValueError:
                    wait_sec = 1.5 * (2 ** (attempt - 1))
                wait_sec = max(0.5, min(wait_sec, 30.0))
                print(
                    f"[WARN] Resend HTTP {exc.code} (attempt {attempt}/{RESEND_MAX_RETRIES}); "
                    f"retrying in {wait_sec:.1f}s...",
                    file=sys.stderr,
                )
                time.sleep(wait_sec)
                continue
            raise RuntimeError(f"Resend HTTP {exc.code}: {err_body}") from exc
        except (urllib.error.URLError, OSError) as exc:
            if attempt < RESEND_MAX_RETRIES:
                wait_sec = 1.5 * (2 ** (attempt - 1))
                print(
                    f"[WARN] Resend network error (attempt {attempt}/{RESEND_MAX_RETRIES}): {exc}; "
                    f"retrying in {wait_sec:.1f}s...",
                    file=sys.stderr,
                )
                time.sleep(wait_sec)
                continue
            raise


def render_daily_email_bodies(
    daily_digest: dict[str, Any],
    day_intercepts: list[dict[str, Any]],
    unsubscribe_url: str,
    latest_briefing: dict[str, Any] | None = None,
) -> tuple[str, str, str]:
    """Build (subject, html_body, text_body) for the Daily Planetary Digest dispatch."""
    dig_id = str(daily_digest.get("id", "DIG"))
    dig_title = str(daily_digest.get("title", "Daily Planetary Digest"))
    dig_date = str(daily_digest.get("date", ""))
    dig_body = str(daily_digest.get("body", "")).strip()
    dig_url = f"{SITE_URL}/entry/{urllib.parse.quote(dig_id)}"
    current_year = datetime.now(timezone.utc).year

    if latest_briefing is None:
        latest_briefing = _load_latest_directorate_briefing()

    subject = f"Directive 88-Alpha Daily Digest [{dig_date}]: {dig_title}"

    paras = [p.strip() for p in dig_body.split("\n\n") if p.strip()]
    html_paras: list[str] = []
    for p in paras:
        escaped = html.escape(p).replace(
            "[Inference]",
            '<span style="font-family:Consolas,\'Courier New\',monospace;color:#744210;background:#fef9eb;border:1px solid #ecd69c;padding:1px 5px;font-weight:700;">[Inference]</span>',
        )
        style = (
            "margin:0 0 14px;padding:12px 14px;background:#fefcf5;border-left:3px solid #b7791f;font-size:15px;color:#18221f;"
            if p.startswith("[Inference]")
            else "margin:0 0 14px;font-size:15px;color:#18221f;"
        )
        html_paras.append(f'<p style="{style}">{escaped}</p>')

    intercept_html_items: list[str] = []
    intercept_text_items: list[str] = []
    for item in day_intercepts[:6]:
        iid = str(item.get("id", ""))
        ititle = str(item.get("title", ""))
        idate = str(item.get("date_range") or item.get("date") or "")
        iurl = f"{SITE_URL}/entry/{urllib.parse.quote(iid)}"
        intercept_html_items.append(
            f'<li style="margin:0 0 10px;">'
            f'<span style="font-family:Consolas,\'Courier New\',monospace;color:#135e46;font-size:12px;font-weight:700;">[{html.escape(iid)}]</span> '
            f'<a href="{iurl}" style="color:#0f1916;text-decoration:none;font-weight:600;">{html.escape(ititle)}</a> '
            f'<span style="color:#4a5e58;font-size:12px;">({html.escape(idate)})</span>'
            f"</li>"
        )
        intercept_text_items.append(f"- [{iid}] {ititle} ({idate})\n  {iurl}")

    signals_section_html = ""
    if intercept_html_items:
        signals_section_html = (
            '<div style="margin-top:22px;padding-top:16px;border-top:1px solid #d5dfdc;">'
            '<div style="font-size:12px;letter-spacing:0.08em;color:#1f7a5c;text-transform:uppercase;font-weight:700;margin-bottom:10px;">'
            "Verified Field Intercepts From This Day"
            "</div>"
            f'<ul style="margin:0;padding-left:18px;font-size:14px;line-height:1.55;">{"".join(intercept_html_items)}</ul>'
            "</div>"
        )

    directorate_html = ""
    directorate_text = ""
    if latest_briefing and latest_briefing.get("briefingId"):
        bid = str(latest_briefing.get("briefingId", ""))
        btitle = str(latest_briefing.get("title", bid))
        burl = f"{SITE_URL}/directorate/{urllib.parse.quote(bid)}"
        directorate_html = (
            '<div style="margin-top:18px;padding:12px 14px;background:#f8f9fa;border:1px solid #d5dfdc;border-left:3px solid #b7791f;font-size:13px;">'
            '<strong style="color:#744210;">Latest Directorate Briefing:</strong> '
            f'<a href="{burl}" style="color:#0f1916;text-decoration:none;font-weight:600;">[{html.escape(bid)}] {html.escape(btitle)}</a>'
            "</div>"
        )
        directorate_text = f"\nLatest Directorate Briefing: [{bid}] {btitle}\n{burl}\n"

    html_body = f"""<!DOCTYPE html>
<html lang="en-AU">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>{html.escape(subject)}</title>
</head>
<body style="margin:0;padding:24px 16px;background:#f6f8f7;color:#18221f;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;line-height:1.6;">
  <div style="max-width:620px;margin:0 auto;background:#ffffff;border:1px solid #d5dfdc;border-top:3px solid #1f7a5c;padding:28px;">
    <div style="font-size:12px;letter-spacing:0.08em;color:#1f7a5c;text-transform:uppercase;font-weight:700;margin-bottom:6px;">
      Directive 88-Alpha &middot; Daily Planetary Digest
    </div>
    <div style="font-family:Consolas,'Courier New',monospace;font-size:12px;color:#4a5e58;margin-bottom:10px;">
      [{html.escape(dig_id)}] &middot; {html.escape(dig_date)} UTC
    </div>
    <h1 style="margin:0 0 16px;font-size:21px;line-height:1.3;color:#0f1916;">
      <a href="{dig_url}" style="color:#0f1916;text-decoration:none;">{html.escape(dig_title)}</a>
    </h1>
    {"".join(html_paras)}
    {signals_section_html}
    {directorate_html}
    <div style="margin:22px 0 8px;">
      <a href="{dig_url}" style="display:inline-block;background:#1f7a5c;color:#ffffff;padding:10px 18px;text-decoration:none;font-size:14px;font-weight:600;border-radius:4px;">
        Read Full Digest &amp; Sources
      </a>
    </div>
    <hr style="border:none;border-top:1px solid #e3ebe8;margin:22px 0 14px;">
    <p style="margin:0 0 6px;font-size:12px;color:#4a5e58;">
      You are receiving the Daily Planetary Digest because you subscribed at <a href="{SITE_URL}/" style="color:#135e46;">directive88.org</a>.
    </p>
    <p style="margin:0;font-size:12px;color:#4a5e58;">
      &copy; {current_year} Directive 88-Alpha &middot;
      <a href="{SITE_URL}/directorate" style="color:#135e46;">Directorate Briefings</a> &middot;
      <a href="{SITE_URL}/rss" style="color:#135e46;">RSS 2.0 Feed</a> &middot;
      <a href="{html.escape(unsubscribe_url, quote=True)}" style="color:#4a5e58;">Unsubscribe with one click</a>
    </p>
  </div>
</body>
</html>"""

    text_parts = [
        f"Directive 88-Alpha Daily Planetary Digest [{dig_id}] ({dig_date} UTC)",
        dig_title,
        "",
        dig_body,
        "",
    ]
    if intercept_text_items:
        text_parts.append("Verified Field Intercepts From This Day:")
        text_parts.extend(intercept_text_items)
        text_parts.append("")
    if directorate_text:
        text_parts.append(directorate_text.strip())
        text_parts.append("")
    text_parts.extend(
        [
            f"Read online: {dig_url}",
            f"Unsubscribe with one click: {unsubscribe_url}",
        ]
    )
    return subject, html_body, "\n".join(text_parts)


def _dispatch_batches(
    *,
    channel: str,
    cycle_key: str,
    state: dict[str, Any],
    state_last_key: str,
    state_progress_key: str,
    subscribers: list[dict[str, str]],
    render_fn: Any,
    resend_key: str,
    from_address: str,
    reply_to: str,
    force: bool,
) -> int:
    """Send chunked idempotent Resend batches for a given channel (weekly or daily)."""
    if not subscribers:
        print(f"[INFO] No active {channel} subscribers found in D1; marking {cycle_key} as dispatched.")
        state[state_last_key] = cycle_key
        state.pop(state_progress_key, None)
        save_json(STATE_PATH, state)
        return 0

    progress = state.get(state_progress_key)
    if isinstance(progress, dict) and progress.get("cycle") == cycle_key and not force:
        already_sent: set[str] = set(progress.get("hashes", []))
    elif isinstance(progress, dict) and progress.get("week") == cycle_key and not force:
        already_sent = set(progress.get("hashes", []))
    else:
        already_sent = set()

    pending = [
        (sub, recipient_week_hash(f"{channel}:{cycle_key}", sub["email"]))
        for sub in subscribers
        if recipient_week_hash(f"{channel}:{cycle_key}", sub["email"]) not in already_sent
    ]
    if not pending:
        print(f"[INFO] All {len(subscribers)} active {channel} subscribers already received {cycle_key}.")
        state[state_last_key] = cycle_key
        state.pop(state_progress_key, None)
        save_json(STATE_PATH, state)
        return 0

    sent_count = 0
    failed_chunks = 0
    total_chunks = (len(pending) + RESEND_BATCH_MAX - 1) // RESEND_BATCH_MAX

    for chunk_idx in range(0, len(pending), RESEND_BATCH_MAX):
        chunk = pending[chunk_idx : chunk_idx + RESEND_BATCH_MAX]
        batch_messages: list[dict[str, Any]] = []
        chunk_hashes: list[str] = []
        for sub, rhash in chunk:
            unsub_url = f"{SITE_URL}/api/unsubscribe?token={urllib.parse.quote(sub['token'])}"
            subject, html_body, text_body = render_fn(unsub_url)
            batch_messages.append(
                build_resend_message(
                    from_address,
                    sub["email"],
                    subject,
                    html_body,
                    text_body,
                    unsub_url,
                    reply_to=reply_to,
                )
            )
            chunk_hashes.append(rhash)

        chunk_num = (chunk_idx // RESEND_BATCH_MAX) + 1
        idem_key = f"d88-{channel}-{cycle_key}-c{chunk_num}-{chunk_hashes[0]}"
        if force:
            idem_key = f"{idem_key}-f{int(time.time())}"

        try:
            send_batch_via_resend(resend_key, batch_messages, idem_key)
            sent_count += len(chunk)
            already_sent.update(chunk_hashes)
        except Exception as exc:
            failed_chunks += 1
            print(
                f"[WARN] Failed sending {channel} batch chunk {chunk_num}/{total_chunks} "
                f"({len(chunk)} recipients): {exc}",
                file=sys.stderr,
            )

        if chunk_num < total_chunks:
            time.sleep(RESEND_CHUNK_PAUSE_SEC)

    print(
        f"[INFO] Dispatched {channel} briefing ({cycle_key}) to {sent_count}/{len(pending)} pending "
        f"({len(already_sent)}/{len(subscribers)} total active {channel} subscribers)."
    )

    if failed_chunks == 0:
        state[state_last_key] = cycle_key
        state.pop(state_progress_key, None)
        save_json(STATE_PATH, state)
        return 0

    state[state_progress_key] = {
        "cycle": cycle_key,
        "week": cycle_key,
        "hashes": sorted(already_sent),
    }
    save_json(STATE_PATH, state)
    return 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Dispatch weekly Internal Log and Daily Planetary Digest emails to D1 subscribers."
    )
    parser.add_argument(
        "--mode",
        choices=("all", "weekly", "daily"),
        default="all",
        help="Which briefing channel(s) to evaluate and dispatch (default: all).",
    )
    parser.add_argument("--dry-run", action="store_true", help="Render email preview(s) without sending.")
    parser.add_argument("--force", action="store_true", help="Force-dispatch weekly (or selected mode) even if already sent.")
    parser.add_argument("--force-daily", action="store_true", help="Force-dispatch the latest Daily Planetary Digest.")
    args = parser.parse_args(argv)

    load_local_env(ENV_PATH)

    if not STATE_PATH.is_file() or not ARCHIVE_INDEX_PATH.is_file():
        print("[WARN] state.json or site/archive-index.json missing; skipping newsletter dispatch.")
        return 0

    state = load_json(STATE_PATH)
    archive = load_json(ARCHIVE_INDEX_PATH)
    entries = list(archive.get("entries", []))

    check_weekly = args.mode in ("all", "weekly")
    check_daily = args.mode in ("all", "daily")

    latest_log = archive.get("latest_internal_log")
    last_generated_week = state.get("last_internal_log_week")
    last_dispatched_week = state.get("last_dispatched_email_week")
    week_key = str(last_generated_week or (latest_log.get("id") if latest_log else "") or "unknown")
    weekly_due = bool(
        check_weekly
        and latest_log
        and (args.dry_run or args.force or (last_generated_week and last_generated_week != last_dispatched_week))
    )

    latest_daily = next((e for e in entries if e.get("kind") == "daily_digest"), None)
    last_generated_daily = state.get("last_daily_digest_date") or (latest_daily.get("date") if latest_daily else None)
    last_dispatched_daily = state.get("last_dispatched_daily_date")
    daily_key = str(last_generated_daily or "")
    force_daily = bool(args.force_daily or (args.force and args.mode == "daily"))
    daily_due = bool(
        check_daily
        and latest_daily
        and (args.dry_run or force_daily or (last_generated_daily and last_generated_daily != last_dispatched_daily))
    )

    week_intercepts = [e for e in entries if e.get("kind") in ("live", "historical")][:5]
    day_intercepts = (
        [e for e in entries if e.get("kind") in ("live", "historical") and e.get("date") == latest_daily.get("date")]
        if latest_daily
        else []
    )
    if not day_intercepts:
        day_intercepts = week_intercepts[:5]

    if args.dry_run:
        sample_unsub = f"{SITE_URL}/api/unsubscribe?token=example-preview-token"
        if check_weekly and latest_log:
            subject, html_body, text_body = render_email_bodies(latest_log, week_intercepts, sample_unsub)
            print(f"[DRY-RUN][WEEKLY] Subject: {subject}")
            print(f"[DRY-RUN][WEEKLY] Text length: {len(text_body)} chars | HTML length: {len(html_body)} chars")
        if check_daily and latest_daily:
            d_sub, d_html, d_txt = render_daily_email_bodies(latest_daily, day_intercepts, sample_unsub)
            print(f"[DRY-RUN][DAILY] Subject: {d_sub}")
            print(f"[DRY-RUN][DAILY] Text length: {len(d_txt)} chars | HTML length: {len(d_html)} chars")
        return 0

    if not weekly_due and not daily_due:
        print("[INFO] No new weekly Internal Log or Daily Planetary Digest pending email dispatch.")
        return 0

    resend_key = os.environ.get("RESEND_API_KEY", "").strip()
    cf_account = os.environ.get("CLOUDFLARE_ACCOUNT_ID", "").strip()
    cf_db_id = os.environ.get("CLOUDFLARE_D1_DATABASE_ID", "").strip()
    cf_token = os.environ.get("CLOUDFLARE_API_TOKEN", "").strip()
    from_address = os.environ.get("EMAIL_FROM", "").strip() or DEFAULT_FROM
    reply_to = os.environ.get("REPLY_TO", "").strip()

    missing = [
        name
        for name, val in (
            ("RESEND_API_KEY", resend_key),
            ("CLOUDFLARE_ACCOUNT_ID", cf_account),
            ("CLOUDFLARE_D1_DATABASE_ID", cf_db_id),
            ("CLOUDFLARE_API_TOKEN", cf_token),
        )
        if not val
    ]
    if missing:
        print(
            f"[INFO] Email dispatch skipped (configure GitHub Secrets to enable: {', '.join(missing)})."
        )
        return 0

    all_subscribers = fetch_active_subscribers(cf_account, cf_db_id, cf_token)
    exit_code = 0

    if weekly_due and latest_log:
        weekly_subs = [s for s in all_subscribers if s.get("cadence", "weekly") in ("weekly", "both")]
        rc = _dispatch_batches(
            channel="weekly",
            cycle_key=week_key,
            state=state,
            state_last_key="last_dispatched_email_week",
            state_progress_key="dispatched_email_progress",
            subscribers=weekly_subs,
            render_fn=lambda unsub: render_email_bodies(latest_log, week_intercepts, unsub),
            resend_key=resend_key,
            from_address=from_address,
            reply_to=reply_to,
            force=bool(args.force),
        )
        exit_code = max(exit_code, rc)

    if daily_due and latest_daily and daily_key:
        daily_subs = [s for s in all_subscribers if s.get("cadence", "weekly") in ("daily", "both")]
        rc = _dispatch_batches(
            channel="daily",
            cycle_key=daily_key,
            state=state,
            state_last_key="last_dispatched_daily_date",
            state_progress_key="dispatched_daily_progress",
            subscribers=daily_subs,
            render_fn=lambda unsub: render_daily_email_bodies(latest_daily, day_intercepts, unsub),
            resend_key=resend_key,
            from_address=from_address,
            reply_to=reply_to,
            force=force_daily,
        )
        exit_code = max(exit_code, rc)

    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
