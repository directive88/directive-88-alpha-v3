"""Directive 88-Alpha modular static site renderer (Python stdlib only)."""

from .og_cards import generate_og_cards
from .render import (
    build_directorate_index,
    build_rss_feed,
    build_seo_files,
    configure_helpers,
    directorate_permalink_url,
    entry_permalink_url,
    entry_slug,
    load_all_directorate_briefings,
    render_directorate_page,
    render_directorate_pages,
    render_entry_pages,
    render_platform_files,
    render_rss_page,
    render_site,
)
from .templates_directorate import DIRECTORATE_PAGE_TEMPLATE
from .templates_entry import ENTRY_PAGE_TEMPLATE
from .templates_index import SITE_HTML_TEMPLATE
from .templates_rss import RSS_PAGE_TEMPLATE

__all__ = [
    "DIRECTORATE_PAGE_TEMPLATE",
    "ENTRY_PAGE_TEMPLATE",
    "RSS_PAGE_TEMPLATE",
    "SITE_HTML_TEMPLATE",
    "build_directorate_index",
    "build_rss_feed",
    "build_seo_files",
    "configure_helpers",
    "directorate_permalink_url",
    "entry_permalink_url",
    "entry_slug",
    "generate_og_cards",
    "load_all_directorate_briefings",
    "render_directorate_page",
    "render_directorate_pages",
    "render_entry_pages",
    "render_platform_files",
    "render_rss_page",
    "render_site",
]
