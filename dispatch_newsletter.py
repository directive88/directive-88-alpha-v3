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
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parent
STATE_PATH = BASE_DIR / "state.json"
ARCHIVE_INDEX_PATH = BASE_DIR / "site" / "archive-index.json"
ENV_PATH = BASE_DIR / ".env"

SITE_URL = "https://directive88.org"
DEFAULT_FROM = "Observer Unit 11-Gamma <dispatch@relay.directive88.org>"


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
    """Query active subscribers from Cloudflare D1 via the REST API."""
    url = f"https://api.cloudflare.com/client/v4/accounts/{account_id}/d1/database/{database_id}/query"
    payload = json.dumps(
        {
            "sql": (
                "SELECT email, unsubscribe_token FROM subscribers "
                "WHERE status = 'active' ORDER BY id ASC;"
            )
        }
    ).encode("utf-8")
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
    rows = results[0].get("results", []) if results else []
    subscribers: list[dict[str, str]] = []
    for row in rows:
        email = str(row.get("email", "")).strip()
        token = str(row.get("unsubscribe_token", "")).strip()
        if email:
            subscribers.append({"email": email, "token": token})
    return subscribers


def render_email_bodies(
    internal_log: dict[str, Any],
    week_intercepts: list[dict[str, Any]],
    unsubscribe_url: str,
) -> tuple[str, str, str]:
    """Build (subject, html_body, text_body) for the weekly dispatch."""
    log_id = str(internal_log.get("id", "LOG"))
    log_title = str(internal_log.get("title", "Observer Internal Log"))
    log_status = str(internal_log.get("status", "Weekly Orbital Synthesis"))
    log_range = str(internal_log.get("date_range", ""))
    log_body = str(internal_log.get("body", "")).strip()
    log_url = f"{SITE_URL}/entry/{urllib.parse.quote(log_id)}"

    subject = f"[{log_id}] {log_title} // {log_status}"

    paras = [p.strip() for p in log_body.split("\n\n") if p.strip()]
    html_paras: list[str] = []
    for p in paras:
        escaped = html.escape(p).replace(
            "[Inference]",
            '<span style="color:#f2c14e;background:rgba(242,193,78,0.15);padding:1px 5px;font-weight:700;">[Inference]</span>',
        )
        style = (
            "margin:0 0 12px;padding:10px 14px;background:rgba(242,193,78,0.06);border-left:2px solid #f2c14e;font-size:14px;color:#e6f0ec;"
            if p.startswith("[Inference]")
            else "margin:0 0 12px;font-size:14px;color:#d7e7e0;"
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
            f'<span style="color:#45e6a8;font-size:12px;">[{html.escape(iid)}]</span> '
            f'<a href="{iurl}" style="color:#f0faf6;text-decoration:none;font-weight:700;">{html.escape(ititle)}</a> '
            f'<span style="color:#84a498;font-size:12px;">({html.escape(idate)})</span>'
            f"</li>"
        )
        intercept_text_items.append(f"- [{iid}] {ititle} ({idate})\n  {iurl}")

    intercepts_section_html = ""
    if intercept_html_items:
        intercepts_section_html = (
            '<div style="margin-top:22px;padding-top:16px;border-top:1px dashed #1e3a32;">'
            '<div style="font-size:11px;letter-spacing:0.1em;color:#45e6a8;text-transform:uppercase;margin-bottom:10px;font-weight:700;">'
            "TOP VERIFIED SIGNALS FROM THIS CYCLE"
            "</div>"
            f'<ul style="list-style:none;padding:0;margin:0;">{"".join(intercept_html_items)}</ul>'
            "</div>"
        )

    html_body = f"""<!DOCTYPE html>
<html lang="en-AU">
<body style="margin:0;padding:24px;background:#070b0a;color:#d7e7e0;font-family:Consolas,'Courier New',monospace;line-height:1.65;">
  <div style="max-width:620px;margin:0 auto;background:#0c1412;border:1px solid #2e6052;border-top:3px solid #f2c14e;padding:24px;">
    <div style="margin-bottom:10px;">
      <img src="{SITE_URL}/favicon-96x96.png" alt="Directive 88-Alpha" width="28" height="28" style="display:inline-block;vertical-align:middle;border-radius:5px;border:1px solid #2e6052;margin-right:8px;">
      <span style="display:inline-block;vertical-align:middle;font-size:11px;letter-spacing:0.1em;color:#f2c14e;text-transform:uppercase;font-weight:700;">
        DIRECTIVE 88-ALPHA // WEEKLY OBSERVER INTERNAL LOG
      </span>
    </div>
    <div style="font-size:12px;color:#84a498;margin-bottom:14px;">
      [{html.escape(log_id)}] · Status: {html.escape(log_status)} · {html.escape(log_range)}
    </div>
    <h1 style="margin:0 0 16px;font-size:20px;color:#f0faf6;">{html.escape(log_title)}</h1>
    {"".join(html_paras)}
    <div style="margin:18px 0 8px;">
      <a href="{log_url}" style="display:inline-block;background:rgba(242,193,78,0.14);color:#f2c14e;border:1px solid #f2c14e;padding:9px 15px;text-decoration:none;font-size:12px;font-weight:700;text-transform:uppercase;">
        Read Log in Archive
      </a>
      <a href="{SITE_URL}/" style="display:inline-block;margin-left:8px;background:rgba(69,230,168,0.12);color:#45e6a8;border:1px solid #2e6052;padding:9px 15px;text-decoration:none;font-size:12px;text-transform:uppercase;">
        Browse Full Archive
      </a>
    </div>
    {intercepts_section_html}
    <hr style="border:none;border-top:1px solid #1e3a32;margin:22px 0 14px;">
    <p style="margin:0;font-size:11px;color:#84a498;">
      &copy; 2026 Directive 88-Alpha // Observer Unit 11-Gamma ·
      <a href="{SITE_URL}/rss" style="color:#5fd7e6;">RSS 2.0 Feed</a> ·
      <a href="{html.escape(unsubscribe_url, quote=True)}" style="color:#84a498;">Unsubscribe</a>
    </p>
  </div>
</body>
</html>"""

    text_parts = [
        "DIRECTIVE 88-ALPHA // WEEKLY OBSERVER INTERNAL LOG",
        f"[{log_id}] Status: {log_status} | {log_range}",
        log_title,
        "",
        log_body,
        "",
        f"Read in archive: {log_url}",
    ]
    if intercept_text_items:
        text_parts.extend(["", "TOP VERIFIED SIGNALS FROM THIS CYCLE:", *intercept_text_items])
    text_parts.extend(["", f"Full archive: {SITE_URL}/", f"Unsubscribe: {unsubscribe_url}"])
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
) -> dict[str, Any]:
    return {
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


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Dispatch weekly Directive 88-Alpha email to D1 subscribers.")
    parser.add_argument("--dry-run", action="store_true", help="Render email preview without sending.")
    parser.add_argument("--force", action="store_true", help="Dispatch even if this week was already dispatched.")
    args = parser.parse_args(argv)

    load_local_env(ENV_PATH)

    if not STATE_PATH.is_file() or not ARCHIVE_INDEX_PATH.is_file():
        print("[WARN] state.json or site/archive-index.json missing; skipping newsletter dispatch.")
        return 0

    state = load_json(STATE_PATH)
    archive = load_json(ARCHIVE_INDEX_PATH)

    last_generated_week = state.get("last_internal_log_week")
    last_dispatched_week = state.get("last_dispatched_email_week")
    latest_log = archive.get("latest_internal_log")

    if not latest_log:
        print("[INFO] No Observer Internal Log available yet; skipping email dispatch.")
        return 0

    week_key = str(last_generated_week or latest_log.get("id") or "unknown")

    if not args.force and not args.dry_run:
        if not last_generated_week or last_generated_week == last_dispatched_week:
            print("[INFO] No new weekly Observer Internal Log pending email dispatch.")
            return 0

    # Pick top 5 field intercepts from the latest week/date window
    week_intercepts = [
        e
        for e in archive.get("entries", [])
        if e.get("kind") in ("live", "historical")
    ][:5]

    if args.dry_run:
        sample_unsub = f"{SITE_URL}/api/unsubscribe?token=example-preview-token"
        subject, html_body, text_body = render_email_bodies(latest_log, week_intercepts, sample_unsub)
        print(f"[DRY-RUN] Subject: {subject}")
        print(f"[DRY-RUN] Text length: {len(text_body)} chars | HTML length: {len(html_body)} chars")
        return 0

    resend_key = os.environ.get("RESEND_API_KEY", "").strip()
    cf_account = os.environ.get("CLOUDFLARE_ACCOUNT_ID", "").strip()
    cf_db_id = os.environ.get("CLOUDFLARE_D1_DATABASE_ID", "").strip()
    cf_token = os.environ.get("CLOUDFLARE_API_TOKEN", "").strip()
    from_address = os.environ.get("EMAIL_FROM", "").strip() or DEFAULT_FROM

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
            f"[INFO] Weekly email dispatch skipped (configure GitHub Secrets to enable: {', '.join(missing)})."
        )
        return 0

    subscribers = fetch_active_subscribers(cf_account, cf_db_id, cf_token)
    if not subscribers:
        print("[INFO] No active subscribers found in D1; marking week as dispatched.")
        state["last_dispatched_email_week"] = week_key
        state.pop("dispatched_email_progress", None)
        save_json(STATE_PATH, state)
        return 0

    # Resume safely from partial runs without ever double-sending to already-dispatched recipients
    progress = state.get("dispatched_email_progress")
    if isinstance(progress, dict) and progress.get("week") == week_key and not args.force:
        already_sent: set[str] = set(progress.get("hashes", []))
    else:
        already_sent = set()

    pending = [
        (sub, recipient_week_hash(week_key, sub["email"]))
        for sub in subscribers
        if recipient_week_hash(week_key, sub["email"]) not in already_sent
    ]
    if not pending:
        print(f"[INFO] All {len(subscribers)} active subscribers already received week {week_key}.")
        state["last_dispatched_email_week"] = week_key
        state.pop("dispatched_email_progress", None)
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
            subject, html_body, text_body = render_email_bodies(latest_log, week_intercepts, unsub_url)
            batch_messages.append(
                build_resend_message(from_address, sub["email"], subject, html_body, text_body, unsub_url)
            )
            chunk_hashes.append(rhash)

        chunk_num = (chunk_idx // RESEND_BATCH_MAX) + 1
        idem_key = f"d88-{week_key}-c{chunk_num}-{chunk_hashes[0]}"
        if args.force:
            idem_key = f"{idem_key}-f{int(time.time())}"

        try:
            send_batch_via_resend(resend_key, batch_messages, idem_key)
            sent_count += len(chunk)
            already_sent.update(chunk_hashes)
        except Exception as exc:
            failed_chunks += 1
            print(
                f"[WARN] Failed sending weekly batch chunk {chunk_num}/{total_chunks} "
                f"({len(chunk)} recipients): {exc}",
                file=sys.stderr,
            )

        if chunk_num < total_chunks:
            time.sleep(RESEND_CHUNK_PAUSE_SEC)

    print(
        f"[INFO] Dispatched weekly Observer Internal Log to {sent_count}/{len(pending)} pending "
        f"({len(already_sent)}/{len(subscribers)} total active subscribers)."
    )

    if failed_chunks == 0:
        state["last_dispatched_email_week"] = week_key
        state.pop("dispatched_email_progress", None)
        save_json(STATE_PATH, state)
        return 0

    # Persist partial progress hashes so the next cycle retries only unsent subscribers
    state["dispatched_email_progress"] = {
        "week": week_key,
        "hashes": sorted(already_sent),
    }
    save_json(STATE_PATH, state)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
