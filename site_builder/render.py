"""Static site rendering pipeline for Directive 88-Alpha (stdlib only)."""

from __future__ import annotations

import html
import json
import re
import urllib.parse
from datetime import datetime, timedelta, timezone
from email.utils import format_datetime
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape as xml_escape

from .templates_directorate import DIRECTORATE_PAGE_TEMPLATE
from .templates_entry import ENTRY_PAGE_TEMPLATE
from .templates_index import SITE_HTML_TEMPLATE
from .templates_rss import RSS_PAGE_TEMPLATE

# Shared constants & formatting helpers bound by agent.py on import.
SITE_URL: str = "https://directive88.org"
LEGACY_REDIRECTS_PATH: Path = Path(__file__).resolve().parent.parent / "src" / "content" / "legacy_redirects.json"
clean_signal_url: Any = None
display_signal_url: Any = None
epoch_metadata_for_year: Any = None
extract_live_headline_and_body: Any = None
format_88_code: Any = None
format_intercept_body_html: Any = None
format_utc_timestamp: Any = None
next_weekly_synthesis_label: Any = None
render_signals_heading: Any = None
split_body_and_signals: Any = None


def configure_helpers(**kwargs: Any) -> None:
    """Bind shared formatting helpers and constants from agent.py without circular imports."""
    globals().update(kwargs)


def entry_slug(entry_id: str) -> str:
    """Return a clean URL- and filename-safe slug for an archive entry ID."""
    return re.sub(r"[^A-Za-z0-9._-]", "_", str(entry_id).strip()) or "entry"


def entry_permalink_url(entry_id: str) -> str:
    """Return canonical public URL for a static per-entry SEO page."""
    return f"{SITE_URL}/entry/{entry_slug(entry_id)}"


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
    og_entry_slugs: set[str] | None = None,
) -> int:
    """Generate standalone SEO-optimised static HTML pages at site/entry/<id>.html."""
    entry_dir.mkdir(parents=True, exist_ok=True)
    og_slugs = og_entry_slugs or set()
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
        og_image_url = (
            f"{SITE_URL}/og/entry/{slug}.png"
            if slug in og_slugs
            else f"{SITE_URL}/og-card.jpg"
        )
        source_urls = [
            clean_signal_url(str(sig.get("url", "")))
            for sig in (entry.get("signals") or [])
            if clean_signal_url(str(sig.get("url", "")))
        ]
        article_node: dict[str, Any] = {
            "@type": "NewsArticle",
            "headline": title,
            "datePublished": published_iso,
            "dateModified": published_iso,
            "description": compact_desc,
            "mainEntityOfPage": canonical_url,
            "image": [og_image_url],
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
        }
        if source_urls:
            article_node["isBasedOn"] = source_urls

        json_ld = json.dumps(
            {
                "@context": "https://schema.org",
                "@graph": [
                    article_node,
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
            .replace("{{OG_IMAGE_URL}}", html.escape(og_image_url, quote=True))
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
    og_dir_slugs: set[str] | None = None,
) -> int:
    """Render standalone SEO HTML pages for every Directorate Briefing in site/directorate/<id>.html."""
    output_dir.mkdir(parents=True, exist_ok=True)
    og_slugs = og_dir_slugs or set()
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
        og_image_url = (
            f"{SITE_URL}/og/directorate/{slug}.png"
            if slug in og_slugs
            else f"{SITE_URL}/og-card.jpg"
        )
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
                        "image": [og_image_url],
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

        share_title_json = json.dumps(f"{title} · Directorate · Directive 88-Alpha", ensure_ascii=False).replace("</", "<\\/")
        share_text_json = json.dumps(f"[{bid}] {title}", ensure_ascii=False).replace("</", "<\\/")
        canonical_json = json.dumps(canonical_url)

        page = f"""<!DOCTYPE html>
<html lang="en-AU" data-font="sans" data-scanlines="off">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="theme-color" content="#070b0a">
  <meta name="color-scheme" content="dark light">
  <title>{html.escape(title)} · Directorate · Directive 88-Alpha</title>
  <meta name="description" content="{html.escape(meta_desc, quote=True)}">
  <meta name="robots" content="max-image-preview:large">
  <link rel="canonical" href="{html.escape(canonical_url, quote=True)}">
  <meta property="og:site_name" content="Directive 88-Alpha">
  <meta property="og:title" content="{html.escape(f'{title} · Directive 88-Alpha', quote=True)}">
  <meta property="og:description" content="{html.escape(meta_desc, quote=True)}">
  <meta property="og:type" content="article">
  <meta property="og:url" content="{html.escape(canonical_url, quote=True)}">
  <meta property="og:image" content="{html.escape(og_image_url, quote=True)}">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="article:published_time" content="{html.escape(published_iso, quote=True)}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{html.escape(f'{title} · Directive 88-Alpha', quote=True)}">
  <meta name="twitter:description" content="{html.escape(meta_desc, quote=True)}">
  <meta name="twitter:image" content="{html.escape(og_image_url, quote=True)}">
  <link rel="icon" href="/favicon.ico" sizes="32x32">
  <link rel="icon" type="image/png" sizes="32x32" href="/favicon-32x32.png">
  <link rel="icon" type="image/png" sizes="48x48" href="/favicon-48x48.png">
  <link rel="icon" type="image/png" sizes="96x96" href="/favicon-96x96.png">
  <link rel="icon" type="image/svg+xml" href="/favicon.svg">
  <link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">
  <link rel="manifest" href="/site.webmanifest">
  <link rel="alternate" type="application/rss+xml" title="Directive 88-Alpha Global News Feed" href="{SITE_URL}/feed.xml">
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
          <button type="button" id="share-dossier-btn" class="util-btn">Share Dossier</button>
          <a href="/directorate" class="util-btn">All Briefings</a>
          <a href="/" class="util-btn">Latest 24h &amp; Archive</a>
          <a href="/rss" class="util-btn">RSS</a>
          <span class="unit-callsign">UNIT 11-GAMMA</span>
        </div>
      </div>
      <div class="station-brand-row">
        <svg class="station-logo" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="38" height="38" role="img" aria-label="Directive 88-Alpha emblem" style="background:#070b0a;display:block;forced-color-adjust:none;">
          <rect width="64" height="64" rx="12" fill="#070b0a"/>
          <path d="M 10 32 A 22 22 0 0 1 32 10" fill="none" stroke="#45e6a8" stroke-width="1" opacity="0.78"/>
          <path d="M 54 32 A 22 22 0 0 1 32 54" fill="none" stroke="#45e6a8" stroke-width="1" opacity="0.78"/>
          <circle cx="32" cy="32" r="20" fill="none" stroke="#45e6a8" stroke-width="2.4"/>
          <circle cx="32" cy="32" r="4.2" fill="none" stroke="#45e6a8" stroke-width="1.2"/>
          <circle cx="32" cy="32" r="1.6" fill="#45e6a8"/>
          <ellipse cx="32" cy="32" rx="30" ry="10.5" fill="none" stroke="#5fd7e6" stroke-width="2.2" transform="rotate(-42 32 32)"/>
          <circle cx="53.5" cy="12.5" r="4.4" fill="#f2c14e"/>
        </svg>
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
          if (prefs.font === "mono") delete document.documentElement.dataset.font;
          else document.documentElement.dataset.font = "sans";
          if (prefs.scan === "on" && prefs.theme !== "manual") delete document.documentElement.dataset.scanlines;
          else document.documentElement.dataset.scanlines = "off";
        }}
      }} catch (_) {{}}
      const shareBtn = document.getElementById("share-dossier-btn");
      if (shareBtn) {{
        shareBtn.addEventListener("click", async () => {{
          const url = {canonical_json};
          if (navigator.share) {{
            try {{
              await navigator.share({{ title: {share_title_json}, text: {share_text_json}, url }});
              return;
            }} catch (err) {{
              if (err && err.name === "AbortError") return;
            }}
          }}
          if (navigator.clipboard && navigator.clipboard.writeText) {{
            navigator.clipboard.writeText(url).catch(() => {{}});
          }}
          const orig = shareBtn.textContent;
          shareBtn.textContent = "Copied!";
          setTimeout(() => {{ shareBtn.textContent = orig; }}, 1400);
        }});
      }}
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
  Content-Security-Policy: default-src 'self'; script-src 'self' 'unsafe-inline' https://static.cloudflareinsights.com https://challenges.cloudflare.com; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; font-src 'self' data:; connect-src 'self' https://cloudflareinsights.com https://challenges.cloudflare.com; frame-src https://challenges.cloudflare.com; object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'none'; upgrade-insecure-requests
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

/og/*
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


def _parse_entry_utc(entry: dict[str, Any]) -> datetime | None:
    """Parse an entry's ISO-8601 UTC sort_key or date into a timezone-aware datetime."""
    raw = str(entry.get("sort_key") or entry.get("date") or "").strip()
    if not raw:
        return None
    try:
        if "T" in raw:
            return datetime.fromisoformat(raw.replace("Z", "+00:00")).astimezone(timezone.utc)
        if re.match(r"^\d{4}-\d{2}-\d{2}$", raw):
            return datetime.fromisoformat(f"{raw}T12:00:00+00:00")
    except ValueError:
        return None
    return None


def _select_on_this_day_entries(
    entries: list[dict[str, Any]],
    utc_now: datetime,
    window_days: int = 5,
    limit: int = 6,
) -> list[dict[str, Any]]:
    """Select up to `limit` historical entries near today's month/day in prior years."""
    current_year = utc_now.year
    now_doy = utc_now.timetuple().tm_yday
    by_year: dict[int, tuple[int, dict[str, Any]]] = {}
    for entry in entries:
        if entry.get("kind") in ("internal_log", "protocol"):
            continue
        edate = str(entry.get("date") or "")
        if not re.match(r"^\d{4}-\d{2}-\d{2}$", edate):
            continue
        try:
            dt = datetime.fromisoformat(f"{edate}T00:00:00+00:00")
        except ValueError:
            continue
        if dt.year >= current_year:
            continue
        diff = abs(dt.timetuple().tm_yday - now_doy)
        diff = min(diff, 365 - diff)
        if diff <= window_days:
            prev = by_year.get(dt.year)
            if prev is None or diff < prev[0]:
                by_year[dt.year] = (diff, entry)
    picked = [pair[1] for _, pair in sorted(by_year.items(), key=lambda kv: kv[0], reverse=True)]
    return picked[:limit]


def _render_ssr_entry_card(entry: dict[str, Any], today_iso: str, kind_labels: dict[str, str]) -> str:
    """Render an entry card for instant static HTML paint."""
    eid = str(entry.get("id", ""))
    ekind = str(entry.get("kind", "historical"))
    kind_badge = kind_labels.get(ekind, "Field Intercept")
    edate = str(entry.get("date", today_iso))
    edate_range = str(entry.get("date_range", edate))
    etitle = str(entry.get("title", eid))
    eslug = entry_slug(eid)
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
    topics_html = ""
    if entry.get("topics"):
        t_btns = "".join(
            f'<button type="button" class="topic-badge" data-topic="{html.escape(str(tp))}">{html.escape(str(tp))}</button>'
            for tp in entry["topics"]
        )
        topics_html = f'<div class="card-tags">{t_btns}</div>'
    return (
        f'      <article class="intercept-card kind-{html.escape(ekind)}" id="entry-{html.escape(eid)}">\n'
        f'        <header class="card-meta">\n'
        f'          <div class="meta-left">\n'
        f'            <button type="button" class="log-id log-id-btn" data-focus="{html.escape(eid)}" title="Focus this record">{html.escape(eid)}</button>\n'
        f'            <span class="kind-badge">{html.escape(kind_badge)}</span>\n'
        f'          </div>\n'
        f'          <div class="meta-right">\n'
        f'            <time class="log-time" datetime="{html.escape(edate)}">{html.escape(edate_range)}</time>\n'
        f'            <button type="button" class="share-btn" data-quote="{html.escape(eid)}" title="Copy ready-to-post quote snippet">Quote</button>\n'
        f'            <button type="button" class="share-btn" data-card="{html.escape(eid)}" title="Download 1200x675 share card PNG">Card PNG</button>\n'
        f'            <button type="button" class="share-btn" data-share="{html.escape(eid)}" title="Share or copy direct link">Share</button>\n'
        f'          </div>\n'
        f'        </header>\n'
        f'        <h2 class="card-title"><a href="/entry/{html.escape(eslug)}">{html.escape(etitle)}</a></h2>\n'
        f'        <div class="card-body">\n'
        f'          {body_html}{signals_html}\n'
        f'        </div>\n'
        f'        {topics_html}\n'
        f'      </article>'
    )


def render_site(
    state: dict[str, Any],
    utc_now: datetime,
    output_path: Path,
    archive_index: dict[str, Any] | None = None,
    directorate_index: dict[str, Any] | None = None,
) -> None:
    """Generate the responsive dark-mode terminal archive and front-page UI at site/index.html."""
    output_path.parent.mkdir(parents=True, exist_ok=True)

    epoch = html.escape(str(state.get("current_epoch", "Unknown Epoch")))
    epoch_short = html.escape(epoch_metadata_for_year(utc_now.year)["label"])
    quarter = html.escape(str(state.get("current_quarter", "Unknown Quarter")))
    intercepts = list(reversed(state.get("recent_intercepts", [])))
    last_sync = html.escape(utc_now.strftime("%Y-%m-%d · %H:%M UTC"))

    today_iso = utc_now.strftime("%Y-%m-%d")
    all_entries = list(archive_index.get("entries", [])) if archive_index else []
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

    # Rolling Last 24 Hours window (immune to 00:00 UTC rollover gaps across timezones)
    cutoff_24h = utc_now - timedelta(hours=24)
    rolling_24h_entries: list[dict[str, Any]] = []
    for entry in all_entries:
        if entry.get("kind") == "protocol":
            continue
        dt = _parse_entry_utc(entry)
        if dt is not None and dt >= cutoff_24h:
            rolling_24h_entries.append(entry)
    last_24h_count = len(rolling_24h_entries)
    if last_24h_count >= 2:
        front_entries = rolling_24h_entries[:12]
        last_24h_label = f"{last_24h_count} records · rolling 24h"
    else:
        front_entries = [e for e in all_entries if e.get("kind") != "protocol"][:5]
        last_24h_label = (
            f"{last_24h_count} in last 24h · showing latest {len(front_entries)}"
            if last_24h_count > 0
            else f"Quiet orbital window · latest {len(front_entries)} records"
        )

    latest_daily = next((e for e in all_entries if e.get("kind") == "daily_digest"), None)
    latest_daily_href = f"/entry/{entry_slug(str(latest_daily['id']))}" if latest_daily else "/?kind=daily_digest"
    latest_daily_id = str(latest_daily["id"]) if latest_daily else ""

    latest_internal = archive_index.get("latest_internal_log") if archive_index else None
    if latest_internal:
        latest_id = html.escape(str(latest_internal.get("id", "LOG")))
        latest_status_raw = str(latest_internal.get("status", "")).strip() or "Periodic Synthesis"
        latest_status = html.escape(f"Status: {latest_status_raw}")
        latest_epoch = html.escape(str(latest_internal.get("epoch_title", epoch)))
        latest_date_range = html.escape(str(latest_internal.get("date_range", "")))
        latest_title = html.escape(str(latest_internal.get("title", "Observer Internal Log")))
        latest_body_html = format_intercept_body_html(str(latest_internal.get("body", "")))
        latest_weekly_href = f"/entry/{entry_slug(str(latest_internal.get('id', '')))}"
    else:
        latest_id = "PENDING"
        latest_status = "Status: Awaiting Weekly Synthesis"
        latest_epoch = epoch
        latest_date_range = html.escape(quarter)
        latest_title = "Observer Internal Log: Awaiting First Weekly Pass"
        latest_body_html = '<p class="intercept-para">No Observer Internal Log recorded yet.</p>'
        latest_weekly_href = "/?kind=internal_log"

    # Featured Directorate Briefing showcase card
    briefings = list(directorate_index.get("briefings", [])) if directorate_index else []
    directorate_count = len(briefings)
    if briefings:
        latest_dir = briefings[0]
        dir_id = str(latest_dir.get("briefingId", "DIR"))
        dir_cycle = str(latest_dir.get("cycle", dir_id))
        dir_title = str(latest_dir.get("title", "Directorate Briefing"))
        dir_thesis = str(latest_dir.get("thesis", "")).strip()
        dir_date = str(latest_dir.get("date", ""))
        dir_logs = int(latest_dir.get("logsAnalysed") or 0)
        dir_drift = latest_dir.get("driftIndex")
        drift_badge = (
            f'<span class="dir-feat-chip">Drift Index: <strong>{html.escape(str(dir_drift))}</strong></span>'
            if dir_drift is not None
            else ""
        )
        logs_badge = (
            f'<span class="dir-feat-chip">Synthesised: <strong>{dir_logs} logs</strong></span>'
            if dir_logs > 0
            else ""
        )
        featured_directorate_html = (
            f'<section class="directorate-feature hud-frame" aria-label="Featured Directorate Briefing">\n'
            f'          <div class="dir-feat-top">\n'
            f'            <div class="dir-feat-eyebrow">\n'
            f'              <span class="dir-feat-kicker">Featured Directorate Briefing</span>\n'
            f'              <span class="dir-feat-id">{html.escape(dir_id)}</span>\n'
            f'              <span class="dir-feat-cycle">{html.escape(dir_cycle)}</span>\n'
            f'            </div>\n'
            f'            <span class="dir-feat-date">{html.escape(dir_date)}</span>\n'
            f'          </div>\n'
            f'          <h2 class="directorate-feature-title"><a href="/directorate/{html.escape(entry_slug(dir_id))}">{html.escape(dir_title)}</a></h2>\n'
            f'          <p class="directorate-feature-thesis">{html.escape(dir_thesis)}</p>\n'
            f'          <div class="dir-feat-footer">\n'
            f'            <div class="dir-feat-chips">{logs_badge}{drift_badge}</div>\n'
            f'            <div class="dir-feat-actions">\n'
            f'              <a href="/directorate/{html.escape(entry_slug(dir_id))}" class="dir-feat-primary">Read Full Dossier &rarr;</a>\n'
            f'              <a href="/directorate" class="dir-feat-secondary">All {directorate_count} Directorate Briefings</a>\n'
            f'            </div>\n'
            f'          </div>\n'
            f'        </section>'
        )
    else:
        featured_directorate_html = ""

    kind_labels = {
        "live": "Field Intercept · Live",
        "historical": "Field Intercept · Archive",
        "daily_digest": "Daily Planetary Digest",
        "internal_log": "Observer Internal Log",
        "protocol": "Founding Protocol",
    }

    cards_html: list[str] = []
    if front_entries:
        for entry in front_entries:
            cards_html.append(_render_ssr_entry_card(entry, today_iso, kind_labels))
    elif not intercepts:
        cards_html.append(
            '<article class="intercept-card empty-state">'
            "<p>NO FIELD INTERCEPTS RECORDED IN ACTIVE BUFFER. AWAITING NEXT ORBITAL PASS.</p>"
            "</article>"
        )
    else:
        for idx, item in enumerate(intercepts[:6], start=1):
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
                f'      <article class="intercept-card {card_kind_cls}">\n'
                f'        <header class="card-meta">\n'
                f'          <div class="meta-left">\n'
                f'            <span class="log-id">{html.escape(seq_label)}</span>\n'
                f'            <span class="kind-badge">{card_kind_badge}</span>\n'
                f'          </div>\n'
                f'          <time class="log-time" datetime="{html.escape(ts[:10])}">{uniform_ts}</time>\n'
                f'        </header>\n'
                f'        <h2 class="card-title">{html.escape(headline)}</h2>\n'
                f'        <div class="card-body">\n'
                f'          {body_html}\n'
                f'        </div>\n'
                f'      </article>'
            )

    # Lightweight inline bootstrap (~20 KB) so initial load needs ZERO 740 KB archive-index.json fetch.
    recent_pool = all_entries[:18]
    otd_entries = _select_on_this_day_entries(all_entries, utc_now)
    seen_ids: set[str] = set()
    bootstrap_entries: list[dict[str, Any]] = []
    for item in recent_pool + otd_entries:
        iid = str(item.get("id", ""))
        if iid and iid not in seen_ids:
            seen_ids.add(iid)
            bootstrap_entries.append(item)

    bootstrap_payload = {
        "generated_at": utc_now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "current_date": today_iso,
        "total_entries": total_records,
        "live_count": live_count,
        "last_24h_count": last_24h_count,
        "archived_count": archived_count,
        "internal_log_count": internal_log_count,
        "directorate_count": directorate_count,
        "min_date": min_date,
        "max_date": max_date,
        "max_year": max_year,
        "epochs": archive_index.get("epochs", []) if archive_index else [],
        "topics": archive_index.get("topics", []) if archive_index else [],
        "latest_daily_id": latest_daily_id,
        "latest_internal_id": str(latest_internal.get("id", "")) if latest_internal else "",
        "entries": bootstrap_entries,
        "on_this_day": [
            {"id": e.get("id"), "date": e.get("date"), "title": e.get("title")}
            for e in otd_entries
        ],
    }
    bootstrap_json = json.dumps(bootstrap_payload, ensure_ascii=False, separators=(",", ":")).replace(
        "</", "<\\/"
    )

    document = (
        SITE_HTML_TEMPLATE.replace("{{CURRENT_EPOCH}}", epoch)
        .replace("{{CURRENT_EPOCH_SHORT}}", epoch_short)
        .replace("{{CURRENT_QUARTER}}", quarter)
        .replace("{{ARCHIVE_SPAN}}", html.escape(archive_span))
        .replace("{{TOTAL_RECORDS}}", str(total_records))
        .replace("{{LIVE_COUNT}}", str(live_count))
        .replace("{{LAST_24H_COUNT}}", str(last_24h_count))
        .replace("{{LAST_24H_LABEL}}", html.escape(last_24h_label))
        .replace("{{HISTORICAL_COUNT}}", str(historical_count))
        .replace("{{ARCHIVED_COUNT}}", str(archived_count))
        .replace("{{INTERNAL_LOG_COUNT}}", str(internal_log_count))
        .replace("{{DIRECTORATE_COUNT}}", str(directorate_count))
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
        .replace("{{LATEST_WEEKLY_HREF}}", html.escape(latest_weekly_href, quote=True))
        .replace("{{LATEST_DAILY_HREF}}", html.escape(latest_daily_href, quote=True))
        .replace("{{NEXT_INTERNAL_SCHEDULE}}", html.escape(str(next_schedule)))
        .replace("{{FEATURED_DIRECTORATE_HTML}}", featured_directorate_html)
        .replace("{{BOOTSTRAP_JSON}}", bootstrap_json)
        .replace("{{FALLBACK_CARDS}}", "\n".join(cards_html))
    )
    output_path.write_text(document, encoding="utf-8")



