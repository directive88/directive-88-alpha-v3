"""HTML template for the Directorate Briefings hub (site/directorate.html)."""

DIRECTORATE_PAGE_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en-AU" data-font="sans" data-scanlines="off">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="theme-color" content="#070b0a">
  <meta name="color-scheme" content="dark light">
  <title>Directorate · Directive 88-Alpha</title>
  <meta name="description" content="Periodic strategic synthesis dossiers analysing global trends, institutional shifts, and archive telemetry across the Directive 88-Alpha record.">
  <meta name="robots" content="max-image-preview:large">
  <meta property="og:site_name" content="Directive 88-Alpha">
  <meta property="og:title" content="Directorate Briefings · Directive 88-Alpha">
  <meta property="og:description" content="Periodic strategic synthesis dossiers analysing global trends, institutional shifts, and archive telemetry across the Directive 88-Alpha record.">
  <meta property="og:type" content="website">
  <meta property="og:url" content="https://directive88.org/directorate">
  <meta property="og:image" content="https://directive88.org/og-card.jpg">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:image" content="https://directive88.org/og-card.jpg">
  <link rel="canonical" href="https://directive88.org/directorate">
  <link rel="alternate" type="application/rss+xml" title="Directive 88-Alpha Global News Feed" href="https://directive88.org/feed.xml">
  <link rel="icon" href="/favicon.ico" sizes="32x32">
  <link rel="icon" type="image/png" sizes="32x32" href="/favicon-32x32.png">
  <link rel="icon" type="image/png" sizes="48x48" href="/favicon-48x48.png">
  <link rel="icon" type="image/png" sizes="96x96" href="/favicon-96x96.png">
  <link rel="icon" type="image/svg+xml" href="/favicon.svg">
  <link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">
  <link rel="manifest" href="/site.webmanifest">
  <script type="application/ld+json">{"@context":"https://schema.org","@graph":[{"@type":"CollectionPage","@id":"https://directive88.org/directorate","name":"Directorate Briefings","url":"https://directive88.org/directorate","description":"Periodic strategic synthesis dossiers analysing global trends, institutional shifts, and archive telemetry across the Directive 88-Alpha record.","inLanguage":"en-AU","isPartOf":{"@id":"https://directive88.org/#website"}},{"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"Home","item":"https://directive88.org/"},{"@type":"ListItem","position":2,"name":"Directorate","item":"https://directive88.org/directorate"}]}]}</script>
  <style>
    :root {
      color-scheme: dark;
      --bg: #070b0a;
      --surface: #0c1412;
      --surface-alt: #101c19;
      --surface-hover: #142420;
      --inset: #060a09;
      --border: #1e3a32;
      --border-bright: #2e6052;
      --text: #d7e7e0;
      --text-muted: #84a498;
      --heading: #f0faf6;
      --accent: #45e6a8;
      --accent-dim: rgba(69, 230, 168, 0.12);
      --cyan: #5fd7e6;
      --cyan-dim: rgba(95, 215, 230, 0.12);
      --inference: #f2c14e;
      --inference-bg: rgba(242, 193, 78, 0.12);
      --link: #66d9ef;
      --mono: "Cascadia Code", "JetBrains Mono", "Fira Code", Consolas, "Courier New", monospace;
    }

    :root[data-theme="amber"] {
      --bg: #0c0804;
      --surface: #140e07;
      --surface-alt: #1b130a;
      --surface-hover: #24190d;
      --inset: #080502;
      --border: #3d2a14;
      --border-bright: #66461f;
      --text: #ead9be;
      --text-muted: #ad926e;
      --heading: #fff4e0;
      --accent: #ffb84d;
      --accent-dim: rgba(255, 184, 77, 0.14);
      --cyan: #f59e0b;
      --cyan-dim: rgba(245, 158, 11, 0.14);
      --inference: #ff8559;
      --inference-bg: rgba(255, 133, 89, 0.14);
      --link: #ffd080;
    }

    :root[data-theme="slate"] {
      --bg: #070a10;
      --surface: #0d121d;
      --surface-alt: #131b2b;
      --surface-hover: #192338;
      --inset: #05080d;
      --border: #20304a;
      --border-bright: #334c75;
      --text: #d6e2f5;
      --text-muted: #8ea3c7;
      --heading: #f0f6ff;
      --accent: #7dd3fc;
      --accent-dim: rgba(125, 211, 252, 0.13);
      --cyan: #a78bfa;
      --cyan-dim: rgba(167, 139, 250, 0.13);
      --inference: #fbbf24;
      --inference-bg: rgba(251, 191, 36, 0.13);
      --link: #93c5fd;
    }

    :root[data-theme="violet"] {
      --bg: #090612;
      --surface: #120d21;
      --surface-alt: #1a1230;
      --surface-hover: #241942;
      --inset: #06040d;
      --border: #332459;
      --border-bright: #583f96;
      --text: #e3dbf7;
      --text-muted: #a697cc;
      --heading: #f8f5ff;
      --accent: #c084fc;
      --accent-dim: rgba(192, 132, 252, 0.15);
      --cyan: #67e8f9;
      --cyan-dim: rgba(103, 232, 249, 0.14);
      --inference: #fbbf24;
      --inference-bg: rgba(251, 191, 36, 0.14);
      --link: #d8b4fe;
    }

    :root[data-theme="dark"] {
      --bg: #0a0a0c;
      --surface: #131317;
      --surface-alt: #1c1c22;
      --surface-hover: #25252d;
      --inset: #070709;
      --border: #2c2c35;
      --border-bright: #4b4b59;
      --text: #e4e4e9;
      --text-muted: #9e9eab;
      --heading: #ffffff;
      --accent: #e4e4e9;
      --accent-dim: rgba(228, 228, 233, 0.12);
      --cyan: #93c5fd;
      --cyan-dim: rgba(147, 197, 253, 0.13);
      --inference: #f5c249;
      --inference-bg: rgba(245, 194, 73, 0.14);
      --link: #93c5fd;
    }

    :root[data-theme="manual"] {
      --bg: #f2f3ef;
      --surface: #ffffff;
      --surface-alt: #eaede8;
      --surface-hover: #dfe4dc;
      --inset: #f6f8f5;
      --border: #c6cec8;
      --border-bright: #7d8d84;
      --text: #14201c;
      --text-muted: #42544d;
      --heading: #08120e;
      --accent: #095c3f;
      --accent-dim: rgba(9, 92, 63, 0.11);
      --cyan: #065a70;
      --cyan-dim: rgba(6, 90, 112, 0.11);
      --inference: #8a4b00;
      --inference-bg: rgba(138, 75, 0, 0.11);
      --link: #074f6b;
    }

    :root[data-theme="manual"] body {
      background-image: none !important;
      background-color: var(--bg) !important;
    }

    :root[data-theme="manual"] .station-header,
    :root[data-theme="manual"] .dossier-card,
    :root[data-theme="manual"] .dossier-reader {
      box-shadow: 0 2px 10px rgba(10, 22, 18, 0.06);
    }

    :root[data-theme="manual"] .diagnostic-section {
      background: #fdf6ea;
      border-color: #d9b87a;
    }

    :root[data-font="sans"] .dossier-prose p,
    :root[data-font="sans"] .dossier-thesis,
    :root[data-font="sans"] .station-subtitle {
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
    }

    :root[data-size="large"] .dossier-prose p {
      font-size: 1.03rem;
      line-height: 1.85;
    }

    :root[data-scanlines="off"] body::after {
      display: none !important;
    }

    * { box-sizing: border-box; margin: 0; padding: 0; }

    body {
      background: var(--bg);
      background-image: radial-gradient(circle at 20% 0%, rgba(242, 193, 78, 0.06), transparent 46%),
                        radial-gradient(circle at 82% 10%, rgba(69, 230, 168, 0.05), transparent 42%);
      color: var(--text);
      font-family: var(--mono);
      line-height: 1.65;
      min-height: 100vh;
      padding: 1.5rem 1rem 3.5rem;
      position: relative;
    }

    body::after {
      content: "";
      position: fixed;
      inset: 0;
      pointer-events: none;
      background: repeating-linear-gradient(
        0deg,
        rgba(0, 0, 0, 0) 0px,
        rgba(0, 0, 0, 0) 2px,
        rgba(0, 0, 0, 0.08) 3px
      );
      z-index: 999;
    }

    .terminal-shell {
      max-width: 1080px;
      margin: 0 auto;
    }

    .hud-frame {
      position: relative;
    }

    .hud-frame::before,
    .hud-frame::after {
      content: "";
      position: absolute;
      width: 10px;
      height: 10px;
      border-color: var(--inference);
      border-style: solid;
      pointer-events: none;
      opacity: 0.72;
    }

    .hud-frame::before {
      top: -1px;
      left: -1px;
      border-width: 2px 0 0 2px;
    }

    .hud-frame::after {
      bottom: -1px;
      right: -1px;
      border-width: 0 2px 2px 0;
    }

    .station-header {
      background: var(--surface);
      border: 1px solid var(--border-bright);
      border-top: 3px solid var(--inference);
      padding: 1.35rem 1.55rem 1.25rem;
      margin-bottom: 1.4rem;
      box-shadow: 0 12px 32px rgba(0, 0, 0, 0.36);
    }

    .status-bar {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 0.65rem;
      font-size: 0.72rem;
      letter-spacing: 0.08em;
      text-transform: uppercase;
      color: var(--inference);
      margin-bottom: 0.8rem;
    }

    .status-indicator {
      display: inline-flex;
      align-items: center;
      gap: 0.5rem;
    }

    .pulse-dot {
      width: 8px;
      height: 8px;
      border-radius: 50%;
      background: var(--inference);
      box-shadow: 0 0 10px var(--inference);
      display: inline-block;
    }

    .header-utilities {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 0.45rem;
    }

    .util-btn {
      display: inline-flex;
      align-items: center;
      gap: 0.35rem;
      font-family: var(--mono);
      font-size: 0.72rem;
      letter-spacing: 0.05em;
      text-transform: uppercase;
      color: var(--text);
      background: var(--surface-alt);
      border: 1px solid var(--border-bright);
      padding: 0.32rem 0.65rem;
      text-decoration: none;
      cursor: pointer;
      transition: border-color 0.15s ease, color 0.15s ease, background 0.15s ease;
    }

    .util-btn:hover,
    .util-btn:focus-visible {
      border-color: var(--accent);
      color: var(--accent);
      background: var(--surface-hover);
      outline: none;
    }

    .util-btn.active {
      border-color: var(--inference);
      color: var(--inference);
      background: var(--inference-bg);
    }

    .unit-callsign {
      font-size: 0.7rem;
      color: var(--text-muted);
      border: 1px solid var(--border);
      padding: 0.28rem 0.55rem;
      letter-spacing: 0.08em;
    }

    .station-brand-row {
      display: flex;
      align-items: center;
      gap: 0.75rem;
      margin-bottom: 0.55rem;
    }

    .station-logo {
      border-radius: 4px;
      border: 1px solid var(--border-bright);
      background: var(--inset);
    }

    .station-title {
      font-size: clamp(1.2rem, 2.5vw, 1.65rem);
      color: var(--heading);
      letter-spacing: 0.08em;
      font-weight: 700;
    }

    .station-subtitle {
      font-size: 0.87rem;
      color: var(--text-muted);
      max-width: 78ch;
      margin-bottom: 1rem;
    }

    .telemetry-strip {
      display: flex;
      flex-wrap: wrap;
      gap: 0.6rem 1.25rem;
      padding-top: 0.85rem;
      border-top: 1px solid var(--border);
      font-size: 0.75rem;
      color: var(--text-muted);
    }

    .telemetry-strip strong {
      color: var(--heading);
      font-weight: 600;
    }

    .section-bar {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 0.65rem;
      font-size: 0.75rem;
      letter-spacing: 0.06em;
      text-transform: uppercase;
      color: var(--text-muted);
      margin-bottom: 0.9rem;
      padding-bottom: 0.5rem;
      border-bottom: 1px solid var(--border);
    }

    .section-bar strong {
      color: var(--inference);
    }

    .dossier-list {
      display: flex;
      flex-direction: column;
      gap: 1.15rem;
    }

    .dossier-card {
      background: var(--surface);
      border: 1px solid var(--border-bright);
      border-left: 3px solid var(--inference);
      box-shadow: 0 10px 26px rgba(0, 0, 0, 0.28);
      transition: border-color 0.16s ease, background 0.16s ease;
    }

    .dossier-card.is-open {
      border-color: var(--inference);
    }

    .dossier-summary {
      padding: 1.2rem 1.35rem;
      cursor: pointer;
    }

    .dossier-summary:hover {
      background: var(--surface-alt);
    }

    .dossier-meta-row {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 0.5rem;
      margin-bottom: 0.65rem;
    }

    .dossier-badges {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 0.45rem;
    }

    .briefing-id {
      font-size: 0.74rem;
      font-weight: 700;
      letter-spacing: 0.08em;
      color: var(--inference);
      background: var(--inference-bg);
      border: 1px solid rgba(242, 193, 78, 0.42);
      padding: 0.16rem 0.52rem;
    }

    .clearance-badge {
      font-size: 0.68rem;
      letter-spacing: 0.08em;
      text-transform: uppercase;
      color: var(--cyan);
      background: var(--cyan-dim);
      border: 1px solid rgba(95, 215, 230, 0.35);
      padding: 0.16rem 0.5rem;
    }

    .cycle-label {
      font-size: 0.74rem;
      color: var(--text-muted);
      letter-spacing: 0.05em;
    }

    .dossier-title {
      font-size: clamp(1.02rem, 1.9vw, 1.24rem);
      color: var(--heading);
      line-height: 1.35;
      margin-bottom: 0.65rem;
      font-weight: 700;
    }

    .dossier-thesis {
      font-size: 0.88rem;
      color: var(--text);
      border-left: 2px solid var(--border-bright);
      padding: 0.45rem 0.75rem;
      background: var(--inset);
      margin-bottom: 0.85rem;
    }

    .dossier-thesis-label {
      font-size: 0.68rem;
      letter-spacing: 0.08em;
      text-transform: uppercase;
      color: var(--inference);
      display: block;
      margin-bottom: 0.2rem;
      font-weight: 700;
    }

    .dossier-kpi-row {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 0.65rem;
    }

    .kpi-pills {
      display: flex;
      flex-wrap: wrap;
      gap: 0.45rem;
    }

    .kpi-pill {
      font-size: 0.72rem;
      color: var(--text-muted);
      background: var(--surface-alt);
      border: 1px solid var(--border);
      padding: 0.22rem 0.55rem;
    }

    .kpi-pill strong {
      color: var(--accent);
      font-weight: 700;
    }

    .kpi-pill.drift strong {
      color: var(--inference);
    }

    .dossier-actions {
      display: flex;
      flex-wrap: wrap;
      gap: 0.45rem;
      align-items: center;
    }

    .dossier-detail {
      border-top: 1px solid var(--border-bright);
      padding: 1.35rem;
      background: var(--inset);
      display: none;
    }

    .dossier-card.is-open .dossier-detail {
      display: block;
    }

    .tx-header {
      background: var(--surface);
      border: 1px solid var(--border-bright);
      padding: 1rem 1.15rem;
      margin-bottom: 1.25rem;
    }

    .tx-header-kicker {
      font-size: 0.7rem;
      letter-spacing: 0.1em;
      text-transform: uppercase;
      color: var(--inference);
      margin-bottom: 0.65rem;
      font-weight: 700;
    }

    .tx-meta-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(175px, 1fr));
      gap: 0.65rem 1rem;
      padding-bottom: 0.85rem;
      margin-bottom: 0.85rem;
      border-bottom: 1px solid var(--border);
    }

    .tx-field-label {
      display: block;
      font-size: 0.66rem;
      letter-spacing: 0.08em;
      text-transform: uppercase;
      color: var(--text-muted);
    }

    .tx-field-val {
      font-size: 0.8rem;
      color: var(--heading);
      font-weight: 600;
    }

    .tx-metrics-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
      gap: 0.65rem;
    }

    .metric-cell {
      background: var(--surface-alt);
      border: 1px solid var(--border);
      padding: 0.55rem 0.7rem;
    }

    .metric-val {
      font-size: 0.96rem;
      color: var(--accent);
      font-weight: 700;
      margin-top: 0.15rem;
    }

    .metric-cell.drift-cell .metric-val {
      color: var(--inference);
    }

    .topic-chips {
      display: flex;
      flex-wrap: wrap;
      gap: 0.4rem;
      margin-top: 0.75rem;
    }

    .topic-chip {
      font-size: 0.7rem;
      color: var(--cyan);
      background: var(--cyan-dim);
      border: 1px solid rgba(95, 215, 230, 0.28);
      padding: 0.16rem 0.5rem;
    }

    .briefing-section {
      background: var(--surface);
      border: 1px solid var(--border);
      padding: 1.15rem 1.25rem;
      margin-bottom: 1rem;
    }

    .briefing-section.diagnostic-section {
      border-color: rgba(242, 193, 78, 0.45);
      border-left: 3px solid var(--inference);
      background: linear-gradient(180deg, rgba(242, 193, 78, 0.05), var(--surface));
    }

    .briefing-section-title {
      font-size: 0.84rem;
      letter-spacing: 0.08em;
      text-transform: uppercase;
      color: var(--accent);
      margin-bottom: 0.75rem;
      padding-bottom: 0.45rem;
      border-bottom: 1px solid var(--border);
      font-weight: 700;
    }

    .diagnostic-section .briefing-section-title {
      color: var(--inference);
    }

    .dossier-prose p {
      font-size: 0.91rem;
      line-height: 1.75;
      color: var(--text);
      margin-bottom: 0.85rem;
    }

    .dossier-prose p:last-child {
      margin-bottom: 0;
    }

    .cited-footer {
      background: var(--surface);
      border: 1px solid var(--border-bright);
      padding: 1rem 1.2rem;
      margin-top: 1.1rem;
    }

    .cited-title {
      font-size: 0.74rem;
      letter-spacing: 0.08em;
      text-transform: uppercase;
      color: var(--cyan);
      margin-bottom: 0.7rem;
      font-weight: 700;
    }

    .cited-list {
      list-style: none;
      display: flex;
      flex-direction: column;
      gap: 0.5rem;
    }

    .cited-item {
      display: flex;
      flex-wrap: wrap;
      align-items: baseline;
      gap: 0.45rem 0.7rem;
      font-size: 0.82rem;
      padding: 0.45rem 0.65rem;
      background: var(--surface-alt);
      border: 1px solid var(--border);
    }

    .cited-id {
      font-size: 0.74rem;
      font-weight: 700;
      color: var(--accent);
      white-space: nowrap;
    }

    .cited-link {
      color: var(--link);
      text-decoration: none;
      border-bottom: 1px dotted rgba(102, 217, 239, 0.45);
    }

    .cited-link:hover,
    .cited-link:focus-visible {
      color: var(--accent);
      border-bottom-color: var(--accent);
      outline: none;
    }

    .cited-date {
      font-size: 0.72rem;
      color: var(--text-muted);
      margin-left: auto;
      white-space: nowrap;
    }

    .cited-missing {
      font-size: 0.75rem;
      color: var(--text-muted);
      font-style: italic;
    }

    .empty-state {
      background: var(--surface);
      border: 1px solid var(--border-bright);
      border-left: 3px solid var(--inference);
      padding: 1.6rem 1.45rem;
      text-align: left;
    }

    .empty-state h2 {
      font-size: 0.96rem;
      color: var(--heading);
      letter-spacing: 0.06em;
      text-transform: uppercase;
      margin-bottom: 0.55rem;
    }

    .empty-state p {
      font-size: 0.86rem;
      color: var(--text-muted);
      max-width: 72ch;
      margin-bottom: 0.5rem;
    }

    .station-footer {
      margin-top: 2rem;
      padding-top: 1rem;
      border-top: 1px solid var(--border);
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      gap: 0.6rem;
      font-size: 0.74rem;
      color: var(--text-muted);
    }

    .station-footer a {
      color: var(--link);
      text-decoration: none;
    }

    .station-footer a:hover {
      color: var(--accent);
      text-decoration: underline;
    }

    .drift-panel {
      margin-bottom: 1rem;
      padding: 0.9rem 1.15rem;
      background: var(--bg-panel);
      border: 1px solid var(--border);
    }

    .drift-panel-header {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 0.5rem;
      margin-bottom: 0.6rem;
    }

    .drift-panel-title {
      font-size: 0.72rem;
      letter-spacing: 0.1em;
      text-transform: uppercase;
      color: var(--accent-soft);
      font-weight: 600;
    }

    .drift-panel-stats {
      display: flex;
      flex-wrap: wrap;
      gap: 0.8rem;
      font-size: 0.72rem;
      color: var(--text-muted);
    }

    .drift-panel-stats strong {
      color: var(--accent);
    }

    .drift-chart-svg {
      display: block;
      width: 100%;
      height: 112px;
      overflow: visible;
    }

    .drift-dot {
      cursor: pointer;
      transition: r 0.15s ease;
    }

    .drift-dot:hover {
      r: 5.5;
    }

    .dir-controls {
      display: flex;
      flex-direction: column;
      gap: 0.65rem;
      margin-bottom: 1rem;
      padding: 0.85rem 1.05rem;
      background: var(--bg-panel);
      border: 1px solid var(--border);
    }

    .dir-controls-top {
      display: flex;
      flex-wrap: wrap;
      gap: 0.55rem;
      align-items: center;
    }

    .dir-search-input {
      flex: 1 1 240px;
      background: var(--bg-card);
      border: 1px solid var(--border);
      color: var(--text-main);
      font-family: var(--font-mono);
      font-size: 0.8rem;
      padding: 0.42rem 0.65rem;
      outline: none;
    }

    .dir-search-input:focus {
      border-color: var(--accent);
    }

    .dir-year-pills {
      display: flex;
      flex-wrap: wrap;
      gap: 0.35rem;
    }

    .year-pill {
      background: transparent;
      border: 1px solid var(--border);
      color: var(--text-muted);
      font-family: var(--font-mono);
      font-size: 0.72rem;
      padding: 0.24rem 0.6rem;
      cursor: pointer;
      transition: border-color 0.15s ease, color 0.15s ease, background 0.15s ease;
    }

    .year-pill:hover {
      border-color: var(--accent);
      color: var(--text-main);
    }

    .year-pill.is-active {
      border-color: var(--accent);
      color: var(--accent);
      background: rgba(69, 230, 168, 0.1);
    }

    @media (max-width: 640px) {
      body { padding: 0.9rem 0.65rem 2.5rem; }
      .station-header, .dossier-summary, .dossier-detail { padding: 0.95rem; }
      .dossier-prose p { font-size: 0.98rem; line-height: 1.72; }
      .util-btn, .year-pill { min-height: 44px; }
      .cited-date { margin-left: 0; }
    }

    @media print {
      body { background: #fff !important; color: #111 !important; padding: 0; }
      body::after, .header-utilities, .dossier-actions, .dir-controls, .drift-panel { display: none !important; }
      .dossier-detail { display: block !important; background: #fff !important; }
      .station-header, .dossier-card, .tx-header, .briefing-section, .cited-footer {
        background: #fff !important;
        color: #111 !important;
        border-color: #999 !important;
        box-shadow: none !important;
      }
      a { color: #111 !important; }
    }
  </style>
</head>
<body>
  <main class="terminal-shell">
    <header class="station-header hud-frame">
      <div class="status-bar">
        <span class="status-indicator"><span class="pulse-dot"></span>HIGH-CLEARANCE UPLINK // HOMEWORLD DIRECTORATE</span>
        <div class="header-utilities">
          <a href="/" class="util-btn">Latest 24h &amp; Archive</a>
          <a href="/rss" class="util-btn">RSS Feed</a>
          <span class="unit-callsign">UNIT 11-GAMMA</span>
        </div>
      </div>
      <div class="station-brand-row">
        <svg class="station-logo" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="40" height="40" role="img" aria-label="Directive 88-Alpha emblem" style="background:#070b0a;display:block;forced-color-adjust:none;">
          <rect width="64" height="64" rx="12" fill="#070b0a"/>
          <path d="M 10 32 A 22 22 0 0 1 32 10" fill="none" stroke="#45e6a8" stroke-width="1" opacity="0.78"/>
          <path d="M 54 32 A 22 22 0 0 1 32 54" fill="none" stroke="#45e6a8" stroke-width="1" opacity="0.78"/>
          <circle cx="32" cy="32" r="20" fill="none" stroke="#45e6a8" stroke-width="2.4"/>
          <circle cx="32" cy="32" r="4.2" fill="none" stroke="#45e6a8" stroke-width="1.2"/>
          <circle cx="32" cy="32" r="1.6" fill="#45e6a8"/>
          <ellipse cx="32" cy="32" rx="30" ry="10.5" fill="none" stroke="#5fd7e6" stroke-width="2.2" transform="rotate(-42 32 32)"/>
          <circle cx="53.5" cy="12.5" r="4.4" fill="#f2c14e"/>
        </svg>
        <h1 class="station-title">DIRECTIVE 88-ALPHA // DIRECTORATE BRIEFINGS</h1>
      </div>
      <p class="station-subtitle">Long-form geopolitical and civilisational syntheses distilled from the Directive 88-Alpha archive by Observer Unit 11-Gamma. Quarterly dossiers span 2020-Q1 through 2026-Q4, with monthly live briefings beginning January 2027.</p>
      <div class="telemetry-strip">
        <span>Recipient: <strong>Homeworld Directorate</strong></span>
        <span>Filed Dossiers: <strong id="dir-count">{{TOTAL_BRIEFINGS}}</strong></span>
        <span>Latest Drift Index: <strong id="dir-latest-drift">{{LATEST_DRIFT}}</strong></span>
        <span>Cadence: <strong>Quarterly (2020–2026) · Monthly (2027+)</strong></span>
        <span>Sync: <strong>{{LAST_SYNC}}</strong></span>
      </div>
    </header>

    <section id="drift-panel" class="drift-panel hud-frame" aria-label="Semantic Drift Index Trajectory" hidden>
      <div class="drift-panel-header">
        <span class="drift-panel-title">Semantic Drift Index Trajectory // Emotive Terms per 1,000 Words</span>
        <div id="drift-stats" class="drift-panel-stats"></div>
      </div>
      <div id="drift-chart-wrap"></div>
    </section>

    <section class="dir-controls hud-frame" aria-label="Filter Directorate Briefings">
      <div class="dir-controls-top">
        <input type="search" id="dir-search" class="dir-search-input" placeholder="Search dossiers by ID, title, thesis, or cycle (e.g. 2024-Q2, sovereignty)..." aria-label="Search Directorate Briefings">
        <button type="button" id="dir-toggle-all-btn" class="util-btn">Expand Visible</button>
      </div>
      <div id="dir-year-pills" class="dir-year-pills" role="group" aria-label="Filter by year"></div>
    </section>

    <div class="section-bar">
      <span id="dir-summary">Showing <strong>{{TOTAL_BRIEFINGS}}</strong> High-Clearance Directorate Briefings</span>
      <span>Channel: Eyes-Only Synthesis // Drift Calibration Active</span>
    </div>

    <section id="directorate-list" class="dossier-list" aria-label="Directorate Briefings">
{{FALLBACK_BRIEFINGS_HTML}}
    </section>

    <footer class="station-footer">
      <span>&copy; {{MAX_YEAR}} DIRECTIVE 88-ALPHA // OBSERVER UNIT 11-GAMMA</span>
      <span><a href="/">Full Interactive Archive (2019-Present)</a> · <a href="/rss">RSS 2.0 Feed</a> · <a href="https://github.com/directive88/directive-88-alpha-v3" target="_blank" rel="noopener noreferrer">Open Source (GitHub)</a> · <a href="https://github.com/directive88/directive-88-alpha-v3/blob/main/LICENSE" target="_blank" rel="noopener noreferrer">MIT Licence</a></span>
    </footer>
  </main>

  <script id="directorate-bootstrap" type="application/json">{{EMBEDDED_BRIEFINGS_JSON}}</script>
  <script>
    (function () {
      const VALID_THEMES = ["phosphor", "amber", "slate", "violet", "dark", "manual"];
      try {
        const rawPrefs = window.localStorage.getItem("d88_reader_prefs");
        if (rawPrefs) {
          const prefs = JSON.parse(rawPrefs);
          if (prefs.theme && VALID_THEMES.includes(prefs.theme)) {
            document.documentElement.dataset.theme = prefs.theme;
          }
          if (prefs.size === "large") {
            document.documentElement.dataset.size = "large";
          }
          if (prefs.font === "mono") {
            delete document.documentElement.dataset.font;
          } else {
            document.documentElement.dataset.font = "sans";
          }
          if (prefs.scan === "on" && prefs.theme !== "manual") {
            delete document.documentElement.dataset.scanlines;
          } else {
            document.documentElement.dataset.scanlines = "off";
          }
        }
      } catch (_) {}

      const listEl = document.getElementById("directorate-list");
      const countEl = document.getElementById("dir-count");
      const latestDriftEl = document.getElementById("dir-latest-drift");
      const summaryEl = document.getElementById("dir-summary");
      const searchEl = document.getElementById("dir-search");
      const yearPillsEl = document.getElementById("dir-year-pills");
      const toggleAllBtn = document.getElementById("dir-toggle-all-btn");
      const driftPanelEl = document.getElementById("drift-panel");
      const driftStatsEl = document.getElementById("drift-stats");
      const driftChartWrapEl = document.getElementById("drift-chart-wrap");

      const LEGACY_BRIEFING_ALIASES = {
        "DIR-001": "DIR-2026-Q4",
        "DIR-2026-12": "DIR-2026-Q4",
        "DIR-H01": "DIR-2020-Q1",
        "DIR-H02": "DIR-2021-Q1",
        "DIR-H03": "DIR-2022-Q1",
        "DIR-H04": "DIR-2022-Q2",
      };

      const uiState = {
        briefings: [],
        year: "ALL",
        query: "",
        archiveMap: null,
        archivePromise: null,
      };

      function escapeHtml(value) {
        return String(value == null ? "" : value)
          .replace(/&/g, "&amp;")
          .replace(/</g, "&lt;")
          .replace(/>/g, "&gt;")
          .replace(/"/g, "&quot;")
          .replace(/'/g, "&#39;");
      }

      function entrySlug(entryId) {
        return String(entryId || "").trim().replace(/[^A-Za-z0-9._-]+/g, "-");
      }

      function formatParagraphs(text) {
        const clean = String(text || "").trim();
        if (!clean) {
          return "<p>No transmission content recorded for this section.</p>";
        }
        return clean
          .split(/\n\s*\n+/)
          .map((block) => block.trim())
          .filter(Boolean)
          .map((block) => `<p>${escapeHtml(block).replace(/\n/g, "<br>")}</p>`)
          .join("");
      }

      function formatDrift(val) {
        const num = Number(val);
        return Number.isFinite(num) ? `${num.toFixed(2)} / 1k words` : "N/A";
      }

      function getRequestedBriefingId() {
        try {
          const params = new URLSearchParams(window.location.search);
          const q = params.get("briefing");
          if (q) return q.trim().toUpperCase();
          const hash = (window.location.hash || "").replace(/^#/, "").trim();
          if (hash) return hash.toUpperCase();
        } catch (_) {}
        return "";
      }

      function syncUrlBriefing(briefingId) {
        try {
          const url = new URL(window.location.href);
          if (briefingId) {
            url.searchParams.set("briefing", briefingId);
          } else {
            url.searchParams.delete("briefing");
          }
          url.hash = "";
          window.history.replaceState(null, "", url.toString());
        } catch (_) {}
      }

      function ensureArchiveMap() {
        if (uiState.archiveMap) return Promise.resolve(uiState.archiveMap);
        if (!uiState.archivePromise) {
          uiState.archivePromise = fetch("./archive-index.json", { cache: "default" })
            .then((r) => (r.ok ? r.json() : null))
            .then((data) => {
              const map = new Map();
              if (data && Array.isArray(data.entries)) {
                data.entries.forEach((entry) => {
                  if (entry && entry.id) map.set(String(entry.id), entry);
                });
              }
              uiState.archiveMap = map;
              return map;
            })
            .catch(() => {
              uiState.archiveMap = new Map();
              return uiState.archiveMap;
            });
        }
        return uiState.archivePromise;
      }

      function renderCitedLogs(citedIds, archiveMap) {
        const ids = Array.isArray(citedIds) ? citedIds : [];
        if (!ids.length) {
          return '<p class="cited-missing">No individual field logs cited in this briefing.</p>';
        }
        const items = ids.map((rawId) => {
          const id = String(rawId || "").trim();
          if (!id) return "";
          const entry = archiveMap ? archiveMap.get(id) : null;
          const href = `/entry/${encodeURIComponent(entrySlug(id))}`;
          if (entry) {
            const dateText = entry.date || "";
            return (
              `<li class="cited-item">` +
                `<span class="cited-id">${escapeHtml(entry.id)}</span>` +
                `<a class="cited-link" href="${href}">${escapeHtml(entry.title || entry.id)}</a>` +
                (dateText ? `<span class="cited-date">${escapeHtml(dateText)}</span>` : "") +
              `</li>`
            );
          }
          return (
            `<li class="cited-item">` +
              `<span class="cited-id">${escapeHtml(id)}</span>` +
              `<a class="cited-link" href="${href}">Open Field Intercept ${escapeHtml(id)}</a>` +
            `</li>`
          );
        }).filter(Boolean);
        return `<ul class="cited-list">${items.join("")}</ul>`;
      }

      function hydrateCitedLogsInCard(card, briefing) {
        if (!card || card.dataset.citedHydrated === "1") return;
        const container = card.querySelector(".cited-list-wrap");
        if (!container) return;
        ensureArchiveMap().then((archiveMap) => {
          container.innerHTML = renderCitedLogs(briefing.citedLogs, archiveMap);
          card.dataset.citedHydrated = "1";
        });
      }

      function renderMetricsBlock(briefing) {
        const metrics = (briefing && typeof briefing.metrics === "object" && briefing.metrics) ? briefing.metrics : {};
        const logsCount = briefing.logsAnalysed != null ? briefing.logsAnalysed : (metrics.totalLogs != null ? metrics.totalLogs : 0);
        const driftVal = briefing.driftIndex != null ? briefing.driftIndex : metrics.driftPer1kWords;
        const totalWords = metrics.totalWords != null ? Number(metrics.totalWords).toLocaleString("en-AU") : "N/A";
        const emotiveHits = metrics.emotiveHits != null ? String(metrics.emotiveHits) : "N/A";
        const dateSpan = metrics.dateSpan ? String(metrics.dateSpan) : (briefing.cycle || "");
        const topTopics = Array.isArray(metrics.topTopics) ? metrics.topTopics : [];
        const topicChips = topTopics.length
          ? `<div class="topic-chips">${topTopics.map((item) => {
              const label = typeof item === "string" ? item : (item && item.topic ? `${item.topic} (${item.count})` : "");
              return label ? `<span class="topic-chip">${escapeHtml(label)}</span>` : "";
            }).join("")}</div>`
          : "";

        return (
          `<div class="tx-metrics-grid">` +
            `<div class="metric-cell"><span class="tx-field-label">Logs Analysed</span><div class="metric-val">${escapeHtml(logsCount)}</div></div>` +
            `<div class="metric-cell drift-cell"><span class="tx-field-label">Semantic Drift Index</span><div class="metric-val">${escapeHtml(formatDrift(driftVal))}</div></div>` +
            `<div class="metric-cell"><span class="tx-field-label">Words Analysed</span><div class="metric-val">${escapeHtml(totalWords)}</div></div>` +
            `<div class="metric-cell"><span class="tx-field-label">Emotive Terms Flagged</span><div class="metric-val">${escapeHtml(emotiveHits)}</div></div>` +
            `<div class="metric-cell"><span class="tx-field-label">Cycle Coverage</span><div class="metric-val" style="font-size:0.8rem;">${escapeHtml(dateSpan)}</div></div>` +
          `</div>` +
          topicChips
        );
      }

      function renderDriftChart(briefings) {
        if (!driftPanelEl || !driftChartWrapEl || !driftStatsEl) return;
        const chrono = briefings
          .slice()
          .reverse()
          .filter((b) => typeof b.driftIndex === "number" && Number.isFinite(b.driftIndex));
        if (chrono.length < 2) {
          driftPanelEl.hidden = true;
          return;
        }
        driftPanelEl.hidden = false;
        const vals = chrono.map((b) => b.driftIndex);
        const minV = Math.min(...vals);
        const maxV = Math.max(...vals);
        const avgV = vals.reduce((a, b) => a + b, 0) / vals.length;
        const latest = chrono[chrono.length - 1];
        driftStatsEl.innerHTML =
          `<span>Min: <strong>${minV.toFixed(2)}</strong></span>` +
          `<span>Avg: <strong>${avgV.toFixed(2)}</strong></span>` +
          `<span>Max: <strong>${maxV.toFixed(2)}</strong></span>` +
          `<span>Latest (${escapeHtml(latest.briefingId)}): <strong>${latest.driftIndex.toFixed(2)}</strong></span>`;

        const w = 960;
        const h = 112;
        const padL = 34;
        const padR = 14;
        const padT = 14;
        const padB = 24;
        const spanX = w - padL - padR;
        const spanY = h - padT - padB;
        const yMax = Math.max(maxV * 1.12, 1);

        const pts = chrono.map((b, i) => {
          const x = padL + (i / (chrono.length - 1)) * spanX;
          const y = padT + spanY - (b.driftIndex / yMax) * spanY;
          return { x, y, b };
        });

        const linePath = pts.map((p, i) => `${i === 0 ? "M" : "L"}${p.x.toFixed(1)},${p.y.toFixed(1)}`).join(" ");
        const areaPath = `${linePath} L${pts[pts.length - 1].x.toFixed(1)},${(padT + spanY).toFixed(1)} L${pts[0].x.toFixed(1)},${(padT + spanY).toFixed(1)} Z`;

        const labels = [];
        const step = Math.max(1, Math.floor(chrono.length / 7));
        pts.forEach((p, i) => {
          if (i === 0 || i === pts.length - 1 || i % step === 0) {
            const shortLbl = String(p.b.briefingId || "").replace(/^DIR-/, "");
            labels.push(`<text x="${p.x.toFixed(1)}" y="${h - 4}" text-anchor="middle" fill="var(--text-muted)" font-size="10">${escapeHtml(shortLbl)}</text>`);
          }
        });

        const dots = pts.map((p) =>
          `<circle class="drift-dot" data-jump-id="${escapeHtml(p.b.briefingId)}" cx="${p.x.toFixed(1)}" cy="${p.y.toFixed(1)}" r="3.6" fill="var(--accent)" stroke="var(--bg-void)" stroke-width="1.4"><title>${escapeHtml(p.b.briefingId)} (${escapeHtml(p.b.cycle)}): ${p.b.driftIndex.toFixed(2)} / 1k words (click to open)</title></circle>`
        ).join("");

        driftChartWrapEl.innerHTML =
          `<svg class="drift-chart-svg" viewBox="0 0 ${w} ${h}" role="img" aria-label="Semantic Drift Index across all Directorate Briefings">` +
            `<line x1="${padL}" y1="${padT}" x2="${w - padR}" y2="${padT}" stroke="var(--border-soft)" stroke-dasharray="3,3" />` +
            `<line x1="${padL}" y1="${(padT + spanY / 2).toFixed(1)}" x2="${w - padR}" y2="${(padT + spanY / 2).toFixed(1)}" stroke="var(--border-soft)" stroke-dasharray="3,3" />` +
            `<line x1="${padL}" y1="${padT + spanY}" x2="${w - padR}" y2="${padT + spanY}" stroke="var(--border)" />` +
            `<text x="${padL - 6}" y="${padT + 4}" text-anchor="end" fill="var(--text-muted)" font-size="10">${yMax.toFixed(0)}</text>` +
            `<text x="${padL - 6}" y="${padT + spanY + 3}" text-anchor="end" fill="var(--text-muted)" font-size="10">0</text>` +
            `<path d="${areaPath}" fill="var(--accent)" opacity="0.12" />` +
            `<path d="${linePath}" fill="none" stroke="var(--accent)" stroke-width="2" />` +
            dots +
            labels.join("") +
          `</svg>`;

        driftChartWrapEl.querySelectorAll(".drift-dot").forEach((dot) => {
          dot.addEventListener("click", () => {
            const bid = dot.getAttribute("data-jump-id") || "";
            if (!bid) return;
            uiState.year = "ALL";
            uiState.query = "";
            if (searchEl) searchEl.value = "";
            renderYearPills();
            renderBriefings(bid.toUpperCase());
          });
        });
      }

      function briefingYear(b) {
        const m = String(b.cycle || b.briefingId || b.date || "").match(/\b(20\d{2})\b/);
        return m ? m[1] : "";
      }

      function renderYearPills() {
        if (!yearPillsEl) return;
        const years = Array.from(new Set(uiState.briefings.map(briefingYear).filter(Boolean))).sort().reverse();
        const pills = ["ALL", ...years];
        yearPillsEl.innerHTML = pills.map((yr) => {
          const active = uiState.year === yr ? " is-active" : "";
          const label = yr === "ALL" ? `All (${uiState.briefings.length})` : yr;
          return `<button type="button" class="year-pill${active}" data-year="${escapeHtml(yr)}">${escapeHtml(label)}</button>`;
        }).join("");
        yearPillsEl.querySelectorAll(".year-pill").forEach((btn) => {
          btn.addEventListener("click", () => {
            uiState.year = btn.getAttribute("data-year") || "ALL";
            renderYearPills();
            renderBriefings("");
          });
        });
      }

      function getFilteredBriefings() {
        const q = uiState.query.trim().toLowerCase();
        return uiState.briefings.filter((b) => {
          if (uiState.year !== "ALL" && briefingYear(b) !== uiState.year) return false;
          if (!q) return true;
          const hay = `${b.briefingId || ""} ${b.cycle || ""} ${b.title || ""} ${b.thesis || ""}`.toLowerCase();
          return hay.includes(q);
        });
      }

      function renderBriefings(initialOpenId) {
        const total = uiState.briefings.length;
        const filtered = getFilteredBriefings();
        const count = filtered.length;
        if (countEl) countEl.textContent = String(total);
        if (latestDriftEl) {
          latestDriftEl.textContent = total ? formatDrift(uiState.briefings[0].driftIndex) : "Awaiting Cycle 1";
        }
        if (summaryEl) {
          if (count === total) {
            summaryEl.innerHTML = `Showing <strong>${total}</strong> High-Clearance Directorate Briefing${total === 1 ? "" : "s"}`;
          } else {
            summaryEl.innerHTML = `Showing <strong>${count}</strong> of <strong>${total}</strong> Directorate Briefings`;
          }
        }
        if (toggleAllBtn) toggleAllBtn.textContent = "Expand Visible";

        if (!total) {
          listEl.innerHTML =
            `<article class="empty-state hud-frame">` +
              `<h2>No Directorate Briefings Filed Yet</h2>` +
              `<p>Observer Unit 11-Gamma transmits high-clearance species-level philosophical syntheses to the Homeworld Directorate.</p>` +
              `<p>Browse the live and historical field record in the <a href="/" style="color:var(--link);">main Directive 88-Alpha archive</a>.</p>` +
            `</article>`;
          return;
        }

        if (!count) {
          listEl.innerHTML =
            `<article class="empty-state hud-frame">` +
              `<h2>No Matching Directorate Briefings</h2>` +
              `<p>No dossiers match the current filter. Clear the search query or select All years.</p>` +
            `</article>`;
          return;
        }

        const resolvedOpenId = LEGACY_BRIEFING_ALIASES[initialOpenId] || initialOpenId;
        const openTarget = resolvedOpenId || (count === 1 ? String(filtered[0].briefingId || "").toUpperCase() : "");
        const byId = new Map(filtered.map((b) => [String(b.briefingId || ""), b]));

        listEl.innerHTML = filtered.map((b) => {
          const bid = String(b.briefingId || "DIR-000");
          const bidUpper = bid.toUpperCase();
          const isOpen = openTarget === bidUpper;
          const content = (b && typeof b.content === "object" && b.content) ? b.content : {};
          const sec1 = content.speciesAssessment || content.species_assessment || "";
          const sec2 = content.strategicImplication || content.strategic_implication || "";
          const sec3 = content.selfDiagnosticAddendum || content.self_diagnostic_addendum || "";
          const citedCount = Array.isArray(b.citedLogs) ? b.citedLogs.length : 0;
          const standaloneHref = `/directorate/${encodeURIComponent(entrySlug(bid))}`;

          return (
            `<article class="dossier-card hud-frame${isOpen ? " is-open" : ""}" id="${escapeHtml(bid)}" data-briefing-id="${escapeHtml(bid)}">` +
              `<div class="dossier-summary" role="button" tabindex="0" aria-expanded="${isOpen ? "true" : "false"}" aria-controls="detail-${escapeHtml(bid)}">` +
                `<div class="dossier-meta-row">` +
                  `<div class="dossier-badges">` +
                    `<span class="briefing-id">${escapeHtml(bid)}</span>` +
                    `<span class="clearance-badge">Directorate Eyes-Only</span>` +
                    `<span class="cycle-label">${escapeHtml(b.cycle || "")}</span>` +
                  `</div>` +
                  `<time class="cycle-label" datetime="${escapeHtml(b.date || "")}">${escapeHtml(b.date || "")}</time>` +
                `</div>` +
                `<h2 class="dossier-title">${escapeHtml(b.title || bid)}</h2>` +
                `<div class="dossier-thesis">` +
                  `<span class="dossier-thesis-label">Core Philosophical Finding</span>` +
                  `${escapeHtml(b.thesis || "")}` +
                `</div>` +
                `<div class="dossier-kpi-row">` +
                  `<div class="kpi-pills">` +
                    `<span class="kpi-pill">Logs Analysed: <strong>${escapeHtml(b.logsAnalysed != null ? b.logsAnalysed : 0)}</strong></span>` +
                    `<span class="kpi-pill drift">Drift Index: <strong>${escapeHtml(formatDrift(b.driftIndex))}</strong></span>` +
                    `<span class="kpi-pill">Cited Transmissions: <strong>${citedCount}</strong></span>` +
                  `</div>` +
                  `<div class="dossier-actions">` +
                    `<a class="util-btn" href="${standaloneHref}">Standalone Page</a>` +
                    `<button type="button" class="util-btn toggle-dossier-btn">${isOpen ? "Close Dossier" : "Open Dossier"}</button>` +
                  `</div>` +
                `</div>` +
              `</div>` +
              `<div class="dossier-detail" id="detail-${escapeHtml(bid)}">` +
                `<div class="tx-header">` +
                  `<div class="tx-header-kicker">Transmission Header // Direct Homeworld Relay</div>` +
                  `<div class="tx-meta-grid">` +
                    `<div><span class="tx-field-label">Origin</span><span class="tx-field-val">Observer Unit 11-Gamma</span></div>` +
                    `<div><span class="tx-field-label">Recipient</span><span class="tx-field-val">${escapeHtml(b.recipient || "Homeworld Directorate")}</span></div>` +
                    `<div><span class="tx-field-label">Briefing ID</span><span class="tx-field-val">${escapeHtml(bid)}</span></div>` +
                    `<div><span class="tx-field-label">Cycle Covered</span><span class="tx-field-val">${escapeHtml(b.cycle || "")}</span></div>` +
                    `<div><span class="tx-field-label">Filed Date (UTC)</span><span class="tx-field-val">${escapeHtml(b.date || "")}</span></div>` +
                  `</div>` +
                  renderMetricsBlock(b) +
                `</div>` +
                `<section class="briefing-section">` +
                  `<h3 class="briefing-section-title">I. Species Assessment</h3>` +
                  `<div class="dossier-prose">${formatParagraphs(sec1)}</div>` +
                `</section>` +
                `<section class="briefing-section">` +
                  `<h3 class="briefing-section-title">II. Strategic Implication</h3>` +
                  `<div class="dossier-prose">${formatParagraphs(sec2)}</div>` +
                `</section>` +
                `<section class="briefing-section diagnostic-section">` +
                  `<h3 class="briefing-section-title">III. Self-Diagnostic Addendum // Calibration Audit</h3>` +
                  `<div class="dossier-prose">${formatParagraphs(sec3)}</div>` +
                `</section>` +
                `<footer class="cited-footer">` +
                  `<div class="cited-title">Cited Transmissions (${citedCount})</div>` +
                  `<div class="cited-list-wrap">${renderCitedLogs(b.citedLogs, uiState.archiveMap)}</div>` +
                  `<div style="margin-top:0.8rem;display:flex;flex-wrap:wrap;gap:0.5rem;">` +
                    `<button type="button" class="util-btn copy-briefing-link-btn" data-briefing-id="${escapeHtml(bid)}">Copy Dossier Link</button>` +
                    `<a class="util-btn" href="${standaloneHref}">Open Standalone Dossier</a>` +
                    `<a class="util-btn" href="/">Explore Full Archive</a>` +
                  `</div>` +
                `</footer>` +
              `</div>` +
            `</article>`
          );
        }).join("");

        listEl.querySelectorAll(".dossier-card").forEach((card) => {
          const summary = card.querySelector(".dossier-summary");
          const toggleBtn = card.querySelector(".toggle-dossier-btn");
          const copyBtn = card.querySelector(".copy-briefing-link-btn");
          const bid = card.getAttribute("data-briefing-id") || "";
          const briefingObj = byId.get(bid);

          if (card.classList.contains("is-open") && briefingObj) {
            hydrateCitedLogsInCard(card, briefingObj);
          }

          function toggleCard(e) {
            if (e && e.target && e.target.closest("a")) return;
            const nowOpen = !card.classList.contains("is-open");
            card.classList.toggle("is-open", nowOpen);
            if (summary) summary.setAttribute("aria-expanded", nowOpen ? "true" : "false");
            if (toggleBtn) toggleBtn.textContent = nowOpen ? "Close Dossier" : "Open Dossier";
            if (nowOpen && briefingObj) hydrateCitedLogsInCard(card, briefingObj);
            syncUrlBriefing(nowOpen ? bid : "");
          }

          if (summary) {
            summary.addEventListener("click", toggleCard);
            summary.addEventListener("keydown", (e) => {
              if (e.key === "Enter" || e.key === " ") {
                e.preventDefault();
                toggleCard(e);
              }
            });
          }

          if (copyBtn) {
            copyBtn.addEventListener("click", (e) => {
              e.stopPropagation();
              const shareUrl = `${window.location.origin}/directorate/${encodeURIComponent(entrySlug(bid))}`;
              if (navigator.clipboard && navigator.clipboard.writeText) {
                navigator.clipboard.writeText(shareUrl).catch(() => {});
              }
              copyBtn.textContent = "Link Copied";
              setTimeout(() => { copyBtn.textContent = "Copy Dossier Link"; }, 1600);
            });
          }
        });

        if (resolvedOpenId) {
          const targetEl = document.getElementById(resolvedOpenId);
          if (targetEl) {
            targetEl.scrollIntoView({ behavior: "smooth", block: "start" });
          }
        }
      }

      function readBootstrapBriefings() {
        try {
          const node = document.getElementById("directorate-bootstrap");
          if (!node) return [];
          const parsed = JSON.parse(node.textContent || "[]");
          return Array.isArray(parsed) ? parsed : [];
        } catch (_) {
          return [];
        }
      }

      if (searchEl) {
        searchEl.addEventListener("input", () => {
          uiState.query = searchEl.value || "";
          renderBriefings("");
        });
      }

      if (toggleAllBtn) {
        toggleAllBtn.addEventListener("click", () => {
          const cards = Array.from(listEl.querySelectorAll(".dossier-card"));
          const anyClosed = cards.some((c) => !c.classList.contains("is-open"));
          const byId = new Map(uiState.briefings.map((b) => [String(b.briefingId || ""), b]));
          cards.forEach((card) => {
            card.classList.toggle("is-open", anyClosed);
            const summary = card.querySelector(".dossier-summary");
            const btn = card.querySelector(".toggle-dossier-btn");
            if (summary) summary.setAttribute("aria-expanded", anyClosed ? "true" : "false");
            if (btn) btn.textContent = anyClosed ? "Close Dossier" : "Open Dossier";
            if (anyClosed) {
              const bid = card.getAttribute("data-briefing-id") || "";
              const bObj = byId.get(bid);
              if (bObj) hydrateCitedLogsInCard(card, bObj);
            }
          });
          toggleAllBtn.textContent = anyClosed ? "Collapse Visible" : "Expand Visible";
        });
      }

      async function init() {
        uiState.briefings = readBootstrapBriefings();
        if (!uiState.briefings.length) {
          try {
            const resp = await fetch("./directorate-index.json", { cache: "no-cache" });
            if (resp.ok) {
              const data = await resp.json();
              if (data && Array.isArray(data.briefings)) uiState.briefings = data.briefings;
            }
          } catch (_) {}
        }
        renderDriftChart(uiState.briefings);
        renderYearPills();
        renderBriefings(getRequestedBriefingId());
      }

      init();
    })();
  </script>
</body>
</html>
"""


