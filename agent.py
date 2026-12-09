#!/usr/bin/env python3
"""Directive 88-Alpha: Exo-Observer automated field intercept and static archive generator."""

from __future__ import annotations

import html
import json
import os
import re
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import feedparser
from google import genai
from google.genai import types

BASE_DIR = Path(__file__).resolve().parent
PROTOCOL_PATH = BASE_DIR / "observer_protocol.md"
STATE_PATH = BASE_DIR / "state.json"
LOGS_DIR = BASE_DIR / "src" / "content" / "logs"
SITE_DIR = BASE_DIR / "site"
INDEX_PATH = SITE_DIR / "index.html"
ENV_PATH = BASE_DIR / ".env"

PRIMARY_MODEL = "gemini-4-hydrogen"
FALLBACK_MODEL = "gemini-3.5-flash-lite"
FEED_TIMEOUT_SECONDS = 15
ENTRIES_PER_FEED = 5
MAX_RECENT_INTERCEPTS = 20

USER_AGENT = (
    "Directive-88-Alpha-Exo-Observer/1.0 "
    "(+https://github.com/directive-88-alpha; Orbital Telemetry Harvester)"
)

FEEDS: list[tuple[str, str]] = [
    ("BBC World", "https://feeds.bbci.co.uk/news/world/rss.xml"),
    ("The Guardian World", "https://www.theguardian.com/world/rss"),
    ("Al Jazeera English", "https://www.aljazeera.com/xml/rss/all.xml"),
    ("Deutsche Welle (DW)", "https://rss.dw.com/rdf/rss-en-top"),
    ("France 24", "https://www.france24.com/en/rss"),
    ("NPR World", "https://feeds.npr.org/1004/rss.xml"),
    ("Channel News Asia (CNA)", "https://www.channelnewsasia.com/api/v1/rss-outbound-feed?_format=xml"),
    ("ABC News Australia", "https://www.abc.net.au/news/feed/51120/rss.xml"),
    ("CNBC World Markets", "https://www.cnbc.com/id/100727362/device/rss/rss.html"),
    ("Nature", "https://www.nature.com/nature.rss"),
    ("NASA", "https://www.nasa.gov/feed/"),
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
    return data


def save_state(path: Path, state: dict[str, Any]) -> None:
    """Persist state.json with formatted indentation."""
    path.write_text(json.dumps(state, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def strip_html(raw: str) -> str:
    """Remove HTML tags and collapse whitespace in feed summaries."""
    cleaned = re.sub(r"<[^>]+>", " ", raw or "")
    cleaned = html.unescape(cleaned)
    return re.sub(r"\s+", " ", cleaned).strip()


def fetch_signals() -> list[dict[str, str]]:
    """Fetch the latest entries from all configured RSS/RDF/Atom feeds."""
    signals: list[dict[str, str]] = []
    for source_name, url in FEEDS:
        req = urllib.request.Request(
            url,
            headers={
                "User-Agent": USER_AGENT,
                "Accept": "application/rss+xml, application/atom+xml, application/rdf+xml, application/xml, text/xml;q=0.9, */*;q=0.8",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=FEED_TIMEOUT_SECONDS) as response:
                raw_bytes = response.read()
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            print(f"[WARN] Feed fetch failed for {source_name} ({url}): {exc}", file=sys.stderr)
            continue

        try:
            parsed = feedparser.parse(raw_bytes)
        except Exception as exc:
            print(f"[WARN] Feed parse failed for {source_name} ({url}): {exc}", file=sys.stderr)
            continue

        entries = getattr(parsed, "entries", []) or []
        if not entries:
            print(f"[WARN] No entries returned for {source_name} ({url})", file=sys.stderr)
            continue

        for entry in entries[:ENTRIES_PER_FEED]:
            title = strip_html(str(entry.get("title", "")))
            link = str(entry.get("link", "")).strip()
            summary = strip_html(str(entry.get("summary", entry.get("description", ""))))
            if len(summary) > 280:
                summary = summary[:277].rstrip() + "..."
            published = str(entry.get("published", entry.get("updated", ""))).strip()
            if title and link:
                signals.append(
                    {
                        "source": source_name,
                        "title": title,
                        "link": link,
                        "published": published,
                        "summary": summary,
                    }
                )

    return signals


def build_prompt(signals: list[dict[str, str]], state: dict[str, Any], utc_now: datetime) -> str:
    """Construct the user prompt with live feed signals and recent intercept history."""
    recent_lines: list[str] = []
    for item in state.get("recent_intercepts", [])[-10:]:
        ts = item.get("timestamp", "unknown")
        summary = item.get("summary", "")
        recent_lines.append(f"- [{ts}] {summary}")
    recent_block = "\n".join(recent_lines) if recent_lines else "None recorded yet."

    signal_lines: list[str] = []
    for idx, sig in enumerate(signals, start=1):
        entry_str = (
            f"{idx}. [{sig['source']}] {sig['title']} | URL: {sig['link']}"
        )
        if sig["published"]:
            entry_str += f" | Published: {sig['published']}"
        if sig["summary"]:
            entry_str += f" | Note: {sig['summary']}"
        signal_lines.append(entry_str)
    signals_block = "\n".join(signal_lines)

    return f"""Current Orbital Telemetry Context:
- UTC Timestamp: {utc_now.strftime('%Y-%m-%dT%H:%M:%SZ')}
- Current Epoch: {state.get('current_epoch', 'Unknown')}
- Current Quarter: {state.get('current_quarter', 'Unknown')}

Recent Intercepts Already Logged (DO NOT repeat these stories or topics):
{recent_block}

Incoming Raw Planetary Signals:
{signals_block}

Task Instructions:
1. Select exactly 2 significant global developments from distinct, unrelated regions or sectors (for example, pairing geopolitics or markets with science, spaceflight, or a different continent) from the Incoming Raw Planetary Signals above that are NOT already covered in Recent Intercepts Already Logged.
2. Write a Field Intercept strictly between 140 and 190 words total across the two paragraphs combined (excluding the Verified Signals list at the end), structured in exactly two short paragraphs with NO preamble, callsign, or greeting line before Paragraph 1:
   - Paragraph 1: Begin immediately with verified empirical facts grounded strictly in the provided signals, explicitly citing the source outlets by name. Integrate relevant archive taxonomy naturally where accurate.
   - Paragraph 2: Provide a causal likelihood estimate weighing competing strategic, economic, or structural incentives visible in the evidence and stating the highest-likelihood explanation. EVERY single sentence in Paragraph 2 MUST begin with `[Inference] `.
3. After a blank line, conclude with a plain-text block starting on its own line with `Verified Signals:` followed by one bullet line per cited source in the format `- Outlet Name: https://exact-url-from-input`.
4. Output plain text only (no title header, no callsign preamble, no markdown bolding, no code fences, no emojis, and no em-dashes or en-dashes). Write strictly in Australian English.
"""


def sanitise_output(text: str) -> str:
    """Enforce formatting hygiene (strip fences and replace long dashes with standard hyphens)."""
    cleaned = text.strip()
    cleaned = re.sub(r"^```[a-zA-Z]*\s*", "", cleaned)
    cleaned = re.sub(r"\s*```$", "", cleaned)
    cleaned = cleaned.replace("\u2014", " - ").replace("\u2013", "-")
    cleaned = re.sub(r" {2,}", " ", cleaned)
    return cleaned.strip()


def generate_intercept(protocol: str, prompt: str) -> tuple[str, str]:
    """Call Gemini API with primary model and automatic fallback."""
    if not (os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")):
        raise RuntimeError(
            "GEMINI_API_KEY is not set in the environment. "
            "Export GEMINI_API_KEY or place it in a local .env file before running agent.py."
        )

    client = genai.Client()
    config = types.GenerateContentConfig(
        system_instruction=protocol,
        temperature=0.4,
    )

    last_error: Exception | None = None
    for model_name in (PRIMARY_MODEL, FALLBACK_MODEL):
        try:
            print(f"[INFO] Invoking Gemini model: {model_name}")
            response = client.models.generate_content(
                model=model_name,
                contents=prompt,
                config=config,
            )
            text = (response.text or "").strip()
            if not text:
                raise RuntimeError(f"Model {model_name} returned an empty response.")
            return sanitise_output(text), model_name
        except Exception as exc:
            last_error = exc
            print(f"[WARN] Model {model_name} failed: {exc}", file=sys.stderr)
            if model_name == PRIMARY_MODEL:
                print(f"[INFO] Falling back to {FALLBACK_MODEL}...", file=sys.stderr)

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
        if lower.startswith("verified signals:") or para.startswith("[Inference]"):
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


def format_intercept_body_html(full_text: str) -> str:
    """Safely render an intercept's paragraphs and Verified Signals list into escaped HTML."""
    blocks = [b.strip() for b in re.split(r"\n\s*\n", full_text.strip()) if b.strip()]
    parts: list[str] = []

    for block in blocks:
        lines = [ln.strip() for ln in block.splitlines() if ln.strip()]
        if lines and lines[0].lower().startswith("verified signals:"):
            parts.append('<div class="signals-block">')
            parts.append('<div class="signals-heading">VERIFIED SIGNALS</div>')
            parts.append('<ul class="signals-list">')
            signal_lines = lines[1:]
            # Handle inline signal on same line if any
            remainder = lines[0][len("verified signals:") :].strip()
            if remainder:
                signal_lines.insert(0, remainder)
            for sig_line in signal_lines:
                item = re.sub(r"^[-*•]\s*", "", sig_line)
                url_match = re.search(r"(https?://[^\s<>]+)", item)
                if url_match:
                    url = url_match.group(1).rstrip(".,);")
                    label = item[: url_match.start()].strip().rstrip(":").strip()
                    safe_url = html.escape(url, quote=True)
                    safe_label = html.escape(label or url)
                    parts.append(
                        f'<li><span class="sig-outlet">{safe_label}</span>: '
                        f'<a href="{safe_url}" target="_blank" rel="noopener noreferrer">{safe_url}</a></li>'
                    )
                else:
                    parts.append(f"<li>{html.escape(item)}</li>")
            parts.append("</ul>")
            parts.append("</div>")
        else:
            joined = " ".join(lines)
            escaped = html.escape(joined)
            highlighted = escaped.replace(
                "[Inference]",
                '<span class="inference-tag">[Inference]</span>',
            )
            is_inference_para = joined.startswith("[Inference]")
            cls = "intercept-para inference-para" if is_inference_para else "intercept-para"
            parts.append(f'<p class="{cls}">{highlighted}</p>')

    return "\n".join(parts)


def render_site(state: dict[str, Any], utc_now: datetime, output_path: Path) -> None:
    """Generate the responsive dark-mode terminal archive at site/index.html."""
    output_path.parent.mkdir(parents=True, exist_ok=True)

    epoch = html.escape(str(state.get("current_epoch", "Unknown Epoch")))
    quarter = html.escape(str(state.get("current_quarter", "Unknown Quarter")))
    intercepts = list(reversed(state.get("recent_intercepts", [])))
    last_sync = html.escape(utc_now.strftime("%Y-%m-%d %H:%M:%S UTC"))
    total_count = len(intercepts)

    cards_html: list[str] = []
    if not intercepts:
        cards_html.append(
            '<article class="intercept-card empty-state">'
            "<p>NO FIELD INTERCEPTS RECORDED IN ACTIVE BUFFER. AWAITING NEXT ORBITAL PASS.</p>"
            "</article>"
        )
    else:
        for idx, item in enumerate(intercepts, start=1):
            ts = html.escape(str(item.get("timestamp", "UNKNOWN_TS")))
            full_text = str(item.get("full_text", item.get("summary", "")))
            body_html = format_intercept_body_html(full_text)
            seq_label = f"LOG-{total_count - idx + 1:03d}"
            cards_html.append(
                f"""      <article class="intercept-card">
        <header class="card-meta">
          <span class="log-id">{html.escape(seq_label)}</span>
          <time class="log-time" datetime="{ts}">{ts}</time>
        </header>
        <div class="card-body">
          {body_html}
        </div>
      </article>"""
            )

    intercepts_section = "\n".join(cards_html)

    document = f"""<!DOCTYPE html>
<html lang="en-AU">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>DIRECTIVE 88-ALPHA // EXO-OBSERVER ARCHIVE</title>
  <style>
    :root {{
      --bg: #070b0a;
      --surface: #0c1412;
      --surface-alt: #101c19;
      --border: #1e3a32;
      --border-bright: #2e6052;
      --text: #d7e7e0;
      --text-muted: #84a498;
      --accent: #45e6a8;
      --accent-dim: rgba(69, 230, 168, 0.12);
      --inference: #f2c14e;
      --inference-bg: rgba(242, 193, 78, 0.12);
      --link: #66d9ef;
      --mono: "Cascadia Code", "JetBrains Mono", "Fira Code", Consolas, "Courier New", monospace;
    }}

    * {{
      box-sizing: border-box;
      margin: 0;
      padding: 0;
    }}

    body {{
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
    }}

    .terminal-shell {{
      max-width: 920px;
      margin: 0 auto;
    }}

    .station-header {{
      background: var(--surface);
      border: 1px solid var(--border-bright);
      border-top: 3px solid var(--accent);
      padding: 1.5rem 1.75rem;
      margin-bottom: 1.75rem;
      box-shadow: 0 12px 32px rgba(0, 0, 0, 0.45);
    }}

    .status-bar {{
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
    }}

    .status-indicator {{
      display: inline-flex;
      align-items: center;
      gap: 0.5rem;
    }}

    .pulse-dot {{
      width: 8px;
      height: 8px;
      border-radius: 50%;
      background: var(--accent);
      box-shadow: 0 0 8px var(--accent);
      display: inline-block;
    }}

    .station-title {{
      font-size: clamp(1.35rem, 3vw, 1.9rem);
      font-weight: 700;
      letter-spacing: 0.06em;
      color: #f0faf6;
      margin-bottom: 0.35rem;
    }}

    .station-subtitle {{
      font-size: 0.88rem;
      color: var(--text-muted);
      margin-bottom: 1.15rem;
    }}

    .telemetry-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
      gap: 0.75rem;
      border-top: 1px solid var(--border);
      padding-top: 1rem;
    }}

    .telemetry-cell {{
      background: var(--surface-alt);
      border: 1px solid var(--border);
      padding: 0.65rem 0.85rem;
    }}

    .telemetry-label {{
      display: block;
      font-size: 0.7rem;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      color: var(--text-muted);
      margin-bottom: 0.2rem;
    }}

    .telemetry-value {{
      font-size: 0.86rem;
      color: #edf7f3;
      word-break: break-word;
    }}

    .feed-section-header {{
      display: flex;
      justify-content: space-between;
      align-items: baseline;
      border-bottom: 1px solid var(--border);
      padding-bottom: 0.5rem;
      margin-bottom: 1.25rem;
      font-size: 0.82rem;
      letter-spacing: 0.08em;
      color: var(--text-muted);
      text-transform: uppercase;
    }}

    .intercept-feed {{
      display: flex;
      flex-direction: column;
      gap: 1.35rem;
    }}

    .intercept-card {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-left: 3px solid var(--accent);
      padding: 1.35rem 1.5rem;
      transition: border-color 0.2s ease;
    }}

    .intercept-card:hover {{
      border-color: var(--border-bright);
      border-left-color: var(--accent);
    }}

    .card-meta {{
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 0.5rem;
      padding-bottom: 0.75rem;
      margin-bottom: 1rem;
      border-bottom: 1px dashed var(--border);
      font-size: 0.8rem;
    }}

    .log-id {{
      background: var(--accent-dim);
      color: var(--accent);
      border: 1px solid var(--border-bright);
      padding: 0.15rem 0.5rem;
      font-weight: 700;
      letter-spacing: 0.06em;
    }}

    .log-time {{
      color: var(--text-muted);
      letter-spacing: 0.04em;
    }}

    .intercept-para {{
      font-size: 0.94rem;
      margin-bottom: 1rem;
      color: var(--text);
    }}

    .inference-para {{
      background: rgba(242, 193, 78, 0.04);
      border-left: 2px solid var(--inference);
      padding: 0.7rem 0.9rem;
    }}

    .inference-tag {{
      display: inline-block;
      color: var(--inference);
      background: var(--inference-bg);
      padding: 0.02rem 0.35rem;
      border-radius: 2px;
      font-weight: 700;
      font-size: 0.85em;
      letter-spacing: 0.02em;
    }}

    .signals-block {{
      margin-top: 1.1rem;
      padding-top: 0.85rem;
      border-top: 1px solid var(--border);
    }}

    .signals-heading {{
      font-size: 0.74rem;
      letter-spacing: 0.1em;
      color: var(--accent);
      margin-bottom: 0.45rem;
      font-weight: 700;
    }}

    .signals-list {{
      list-style: none;
      display: flex;
      flex-direction: column;
      gap: 0.35rem;
      font-size: 0.82rem;
    }}

    .signals-list li {{
      color: var(--text-muted);
      word-break: break-word;
    }}

    .sig-outlet {{
      color: var(--text);
      font-weight: 600;
    }}

    .signals-list a {{
      color: var(--link);
      text-decoration: none;
    }}

    .signals-list a:hover {{
      text-decoration: underline;
    }}

    .empty-state {{
      color: var(--text-muted);
      text-align: center;
      padding: 2.5rem 1.5rem;
    }}

    .station-footer {{
      margin-top: 2.5rem;
      padding-top: 1rem;
      border-top: 1px solid var(--border);
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      gap: 0.5rem;
      font-size: 0.76rem;
      color: var(--text-muted);
    }}

    @media (max-width: 640px) {{
      body {{
        padding: 1rem 0.65rem 2.5rem;
      }}

      .station-header,
      .intercept-card {{
        padding: 1.1rem;
      }}

      .intercept-para {{
        font-size: 0.89rem;
      }}
    }}
  </style>
</head>
<body>
  <main class="terminal-shell">
    <header class="station-header">
      <div class="status-bar">
        <span class="status-indicator"><span class="pulse-dot"></span>ORBITAL UPLINK ACTIVE // SOL-3 HIGH ORBIT</span>
        <span>UNIT 11-GAMMA</span>
      </div>
      <h1 class="station-title">DIRECTIVE 88-ALPHA</h1>
      <p class="station-subtitle">Automated Exo-Observer Field Archive: Clinical Telemetry of the Bipedal Hive</p>
      <div class="telemetry-grid">
        <div class="telemetry-cell">
          <span class="telemetry-label">Current Epoch</span>
          <span class="telemetry-value">{epoch}</span>
        </div>
        <div class="telemetry-cell">
          <span class="telemetry-label">Temporal Quarter</span>
          <span class="telemetry-value">{quarter}</span>
        </div>
        <div class="telemetry-cell">
          <span class="telemetry-label">Last Telemetry Sync</span>
          <span class="telemetry-value">{last_sync}</span>
        </div>
        <div class="telemetry-cell">
          <span class="telemetry-label">Buffered Intercepts</span>
          <span class="telemetry-value">{total_count} / {MAX_RECENT_INTERCEPTS}</span>
        </div>
      </div>
    </header>

    <div class="feed-section-header">
      <span>Reverse Chronological Intercept Stream</span>
      <span>Protocol: Grounded + Causal Inference</span>
    </div>

    <section class="intercept-feed" aria-label="Field Intercepts">
{intercepts_section}
    </section>

    <footer class="station-footer">
      <span>DIRECTIVE 88-ALPHA // OBSERVER UNIT 11-GAMMA</span>
      <span>STATIC ARCHIVE GENERATED AUTOMATICALLY</span>
    </footer>
  </main>
</body>
</html>
"""
    output_path.write_text(document, encoding="utf-8")


def main() -> int:
    load_local_env(ENV_PATH)

    protocol = load_protocol(PROTOCOL_PATH)
    state = load_state(STATE_PATH)
    utc_now = datetime.now(timezone.utc)

    print("[INFO] Harvesting global telemetry signals from 11 feeds...")
    signals = fetch_signals()
    if not signals:
        print("[ERROR] No telemetry signals could be retrieved from any feed.", file=sys.stderr)
        return 1
    print(f"[INFO] Collected {len(signals)} signals across active feeds.")

    prompt = build_prompt(signals, state, utc_now)
    intercept_text, model_used = generate_intercept(protocol, prompt)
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
    save_state(STATE_PATH, state)
    print(f"[INFO] Updated state.json ({len(state['recent_intercepts'])} buffered intercepts).")

    render_site(state, utc_now, INDEX_PATH)
    print(f"[INFO] Generated static archive page: {INDEX_PATH.relative_to(BASE_DIR)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
