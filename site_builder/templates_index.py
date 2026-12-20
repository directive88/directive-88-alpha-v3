"""HTML template for the Directive 88-Alpha main archive page (site/index.html)."""

SITE_HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en-AU">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="theme-color" content="#070b0a">
  <meta name="color-scheme" content="dark light">
  <title>Directive 88-Alpha · Global News Archive</title>
  <meta name="description" content="Independent, ad-free global news archive from December 2019 to present, distilling daily world events into verified facts and clinical analysis.">
  <meta name="robots" content="max-image-preview:large">
  <meta property="og:site_name" content="Directive 88-Alpha">
  <meta property="og:title" content="Directive 88-Alpha · Global News Archive">
  <meta property="og:description" content="Independent, ad-free global news archive from December 2019 to present, distilling daily world events into verified facts and clinical analysis.">
  <meta property="og:type" content="website">
  <meta property="og:url" content="https://directive88.org/">
  <meta property="og:image" content="https://directive88.org/og-card.jpg">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:image" content="https://directive88.org/og-card.jpg">
  <link rel="canonical" href="https://directive88.org/">
  <link rel="alternate" type="application/rss+xml" title="Directive 88-Alpha Global News Feed" href="https://directive88.org/feed.xml">
  <link rel="icon" href="/favicon.ico" sizes="32x32">
  <link rel="icon" type="image/png" sizes="32x32" href="/favicon-32x32.png">
  <link rel="icon" type="image/png" sizes="48x48" href="/favicon-48x48.png">
  <link rel="icon" type="image/png" sizes="96x96" href="/favicon-96x96.png">
  <link rel="icon" type="image/svg+xml" href="/favicon.svg">
  <link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">
  <link rel="manifest" href="/site.webmanifest">
  <script type="application/ld+json">{"@context":"https://schema.org","@graph":[{"@type":"Organization","@id":"https://directive88.org/#organization","name":"Directive 88-Alpha","url":"https://directive88.org/","logo":{"@type":"ImageObject","url":"https://directive88.org/logo-512.png","width":512,"height":512},"sameAs":["https://github.com/directive88/directive-88-alpha-v3"]},{"@type":"WebSite","@id":"https://directive88.org/#website","name":"Directive 88-Alpha","url":"https://directive88.org/","publisher":{"@id":"https://directive88.org/#organization"},"description":"Independent, ad-free global news archive from December 2019 to present, distilling daily world events into verified facts and clinical analysis.","inLanguage":"en-AU","potentialAction":{"@type":"SearchAction","target":"https://directive88.org/?q={search_term_string}","query-input":"required name=search_term_string"}}]}</script>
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
      --accent: #45e6a8;
      --accent-dim: rgba(69, 230, 168, 0.12);
      --cyan: #5fd7e6;
      --cyan-dim: rgba(95, 215, 230, 0.12);
      --inference: #f2c14e;
      --inference-bg: rgba(242, 193, 78, 0.12);
      --heading: #f0faf6;
      --hit-bg: rgba(242, 193, 78, 0.34);
      --hit-text: #fff7d6;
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
      --hit-bg: rgba(255, 184, 77, 0.34);
      --hit-text: #fff7e6;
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
      --hit-bg: rgba(251, 191, 36, 0.32);
      --hit-text: #fffbeb;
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
      --hit-bg: rgba(192, 132, 252, 0.34);
      --hit-text: #faf5ff;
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
      --hit-bg: rgba(245, 194, 73, 0.32);
      --hit-text: #fffbeb;
      --link: #93c5fd;
    }

    :root[data-theme="manual"] {
      color-scheme: light;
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
      --hit-bg: rgba(217, 140, 0, 0.28);
      --hit-text: #08120e;
      --link: #074f6b;
    }

    :root[data-theme="manual"] body {
      background-image: none !important;
      background-color: var(--bg) !important;
    }

    :root[data-theme="manual"] .station-header,
    :root[data-theme="manual"] .glossary-modal,
    :root[data-theme="manual"] .card,
    :root[data-theme="manual"] .intercept-card,
    :root[data-theme="manual"] .search-console,
    :root[data-theme="manual"] .sidebar-card,
    :root[data-theme="manual"] .orbit-card {
      box-shadow: 0 2px 10px rgba(10, 22, 18, 0.06);
    }

    :root[data-theme="manual"] .inference-para {
      background: #fdf6ea;
      border-left-color: var(--inference);
    }

    :root[data-theme="manual"] .internal-log-panel,
    :root[data-theme="manual"] .intercept-card.kind-internal_log {
      background: #fffcf5;
      border-color: #d9b87a;
    }

    :root[data-theme="manual"] .otd-panel {
      background: #f5fbfc;
      border-color: #8cc2cf;
    }

    :root[data-theme="manual"] .popular-panel,
    :root[data-theme="manual"] .subscribe-panel {
      background: #f4fbf8;
      border-color: #86c2ab;
    }

    :root[data-theme="manual"] .topic-badge {
      background: #e6f4ee;
      border-color: #7ab89f;
      color: var(--accent);
    }

    :root[data-theme="manual"] .tax-term::after {
      background: #ffffff;
      color: var(--text);
      border-color: var(--border-bright);
      box-shadow: 0 10px 26px rgba(10, 22, 18, 0.16);
    }

    :root[data-theme="manual"] .orbit-svg-wrap {
      background: #e9f0ed;
    }

    :root[data-theme="manual"] .orbit-land {
      fill: #d4dfd9;
      stroke: #7a9488;
    }

    :root[data-theme="manual"] .orbit-night {
      fill: rgba(15, 28, 36, 0.22);
    }

    * {
      box-sizing: border-box;
      margin: 0;
      padding: 0;
    }

    body {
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
    }

    body.no-scanlines {
      background-image: radial-gradient(circle at top center, rgba(69, 230, 168, 0.045), transparent 60%);
      background-size: 100% 100%;
    }

    body.font-sans .intercept-para,
    body.font-sans .card-title,
    body.font-sans .internal-log-title,
    body.font-sans .station-subtitle,
    body.font-sans .otd-headline,
    body.font-sans .directorate-feature-title,
    body.font-sans .directorate-feature-thesis,
    body.font-sans .subscribe-desc,
    body.font-sans .hiw-body,
    body.font-sans .jump-desc,
    body.font-sans .briefing-headlines li,
    body.font-sans .pop-headline {
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, Helvetica, Arial, sans-serif;
      letter-spacing: 0.005em;
    }

    body.text-large .intercept-para {
      font-size: 1.06rem;
      line-height: 1.78;
    }

    body.text-large .card-title {
      font-size: 1.12rem;
    }

    .terminal-shell {
      max-width: 1200px;
      margin: 0 auto;
    }

    .station-header {
      background: var(--surface);
      border: 1px solid var(--border-bright);
      border-top: 3px solid var(--accent);
      padding: 1.15rem 1.45rem;
      margin-bottom: 1.1rem;
      box-shadow: 0 12px 32px rgba(0, 0, 0, 0.45);
    }

    .telemetry-strip {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 0.45rem 1.1rem;
      border-top: 1px solid var(--border);
      padding-top: 0.7rem;
      margin-top: 0.75rem;
      font-size: 0.74rem;
      color: var(--text-muted);
    }

    .telemetry-strip strong {
      color: var(--heading);
      font-weight: 600;
    }

    .workspace-grid {
      display: grid;
      grid-template-columns: minmax(0, 1fr) 330px;
      gap: 1.35rem;
      align-items: start;
    }

    .main-column {
      min-width: 0;
    }

    .orbital-sidebar {
      display: flex;
      flex-direction: column;
      gap: 1rem;
    }

    .orbital-sidebar .internal-log-panel,
    .orbital-sidebar .subscribe-panel,
    .orbital-sidebar .otd-panel,
    .orbital-sidebar .popular-panel {
      margin-bottom: 0;
      padding: 0.95rem 1.05rem;
    }

    .orbital-sidebar .subscribe-form {
      display: flex;
      flex-direction: column;
      align-items: stretch;
      gap: 0.5rem;
    }

    .orbital-sidebar .subscribe-input,
    .orbital-sidebar .subscribe-submit {
      width: 100%;
      min-width: 0;
      flex: none;
    }

    .orbital-sidebar .internal-log-header,
    .orbital-sidebar .otd-header {
      flex-wrap: nowrap;
      align-items: center;
      gap: 0.5rem;
    }

    .orbital-sidebar .internal-log-toggle {
      flex-shrink: 0;
    }

    .orbital-sidebar .otd-kicker {
      font-size: 0.7rem;
      line-height: 1.3;
    }

    .advanced-filters-drawer .controls-grid {
      grid-template-columns: repeat(5, minmax(0, 1fr));
      gap: 0.55rem;
    }

    .advanced-filters-drawer .control-select,
    .advanced-filters-drawer .control-date {
      height: 36px;
      line-height: 1.2;
      width: 100%;
      min-width: 0;
      padding: 0 0.55rem;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }

    @media (max-width: 860px) {
      .advanced-filters-drawer .controls-grid {
        grid-template-columns: repeat(2, minmax(0, 1fr));
      }

      .advanced-filters-drawer .control-field:last-child {
        grid-column: 1 / -1;
      }
    }

    .sidebar-card {
      background: var(--surface);
      border: 1px solid var(--border);
      padding: 0.95rem 1.05rem;
    }

    .sidebar-card-title {
      font-size: 0.7rem;
      letter-spacing: 0.09em;
      text-transform: uppercase;
      color: var(--accent);
      font-weight: 700;
      margin-bottom: 0.6rem;
    }

    .sidebar-actions-stack {
      display: flex;
      flex-direction: column;
      gap: 0.45rem;
    }

    .sidebar-actions-stack button,
    .sidebar-actions-stack a {
      width: 100%;
      text-align: left;
    }

    .advanced-filters-drawer {
      display: none;
      margin-top: 0.85rem;
      padding-top: 0.85rem;
      border-top: 1px dashed var(--border);
    }

    .advanced-filters-drawer.open {
      display: block;
    }

    .filters-toggle-btn {
      background: var(--surface-alt);
      color: var(--text);
      border: 1px solid var(--border-bright);
      font-family: var(--mono);
      font-size: 0.78rem;
      padding: 0 0.9rem;
      cursor: pointer;
      white-space: nowrap;
      text-transform: uppercase;
      letter-spacing: 0.05em;
    }

    .filters-toggle-btn:hover,
    .filters-toggle-btn.active {
      background: var(--accent-dim);
      border-color: var(--accent);
      color: var(--accent);
    }

    .intercept-card.kind-daily_digest {
      border-left-color: var(--cyan);
      background: linear-gradient(90deg, rgba(95, 215, 230, 0.055), var(--surface) 38%);
    }

    .kind-daily_digest .log-id {
      background: var(--cyan-dim);
      color: var(--cyan);
      border-color: rgba(95, 215, 230, 0.4);
    }

    .card-title a {
      color: inherit;
      text-decoration: none;
    }

    .card-title a:hover {
      color: var(--accent);
    }

    .status-bar {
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
      background: var(--accent);
      box-shadow: 0 0 8px var(--accent);
      display: inline-block;
    }

    .station-brand-row {
      display: flex;
      align-items: center;
      gap: 0.72rem;
      margin-bottom: 0.38rem;
    }

    .station-logo {
      width: 42px;
      height: 42px;
      display: block;
      background: #070b0a;
      forced-color-adjust: none;
      border-radius: 8px;
      border: 1px solid var(--border-bright);
      flex-shrink: 0;
      box-shadow: 0 0 14px rgba(69, 230, 168, 0.14);
    }

    .station-title {
      font-size: clamp(1.35rem, 3vw, 1.9rem);
      font-weight: 700;
      letter-spacing: 0.06em;
      color: var(--heading);
      margin-bottom: 0;
    }

    .station-subtitle {
      font-size: 0.88rem;
      color: var(--text-muted);
      margin-bottom: 1.15rem;
    }

    .telemetry-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
      gap: 0.75rem;
      border-top: 1px solid var(--border);
      padding-top: 1rem;
    }

    .telemetry-cell {
      background: var(--surface-alt);
      border: 1px solid var(--border);
      padding: 0.65rem 0.85rem;
    }

    .telemetry-label {
      display: block;
      font-size: 0.7rem;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      color: var(--text-muted);
      margin-bottom: 0.2rem;
    }

    .telemetry-value {
      font-size: 0.86rem;
      color: var(--heading);
      word-break: break-word;
    }

    /* Featured Latest Observer Internal Log Panel */
    .internal-log-panel {
      background: linear-gradient(135deg, rgba(242, 193, 78, 0.075), var(--surface) 45%);
      border: 1px solid rgba(242, 193, 78, 0.38);
      border-top: 3px solid var(--inference);
      padding: 1.25rem 1.45rem;
      margin-bottom: 1.5rem;
      box-shadow: 0 10px 26px rgba(0, 0, 0, 0.35);
    }

    .internal-log-header {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 0.65rem;
      padding-bottom: 0.75rem;
      margin-bottom: 0.9rem;
      border-bottom: 1px dashed rgba(242, 193, 78, 0.28);
    }

    .internal-log-eyebrow {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 0.5rem;
    }

    .internal-log-kicker {
      font-size: 0.74rem;
      letter-spacing: 0.1em;
      text-transform: uppercase;
      color: var(--inference);
      font-weight: 700;
    }

    .status-pill {
      font-size: 0.68rem;
      letter-spacing: 0.06em;
      text-transform: uppercase;
      color: var(--inference);
      background: var(--inference-bg);
      border: 1px solid rgba(242, 193, 78, 0.42);
      padding: 0.14rem 0.48rem;
    }

    .internal-log-actions {
      display: flex;
      flex-wrap: wrap;
      gap: 0.45rem;
      align-items: center;
    }

    .internal-log-btn {
      background: var(--inference-bg);
      color: var(--inference);
      border: 1px solid rgba(242, 193, 78, 0.45);
      font-family: var(--mono);
      font-size: 0.73rem;
      padding: 0.28rem 0.68rem;
      cursor: pointer;
      letter-spacing: 0.04em;
      transition: background 0.15s ease, border-color 0.15s ease;
    }

    .internal-log-btn:hover,
    .internal-log-btn.active {
      background: rgba(242, 193, 78, 0.24);
      border-color: var(--inference);
    }

    .internal-log-toggle {
      background: transparent;
      color: var(--text-muted);
      border: 1px solid var(--border);
      font-family: var(--mono);
      font-size: 0.72rem;
      padding: 0.28rem 0.6rem;
      cursor: pointer;
    }

    .internal-log-toggle:hover {
      color: var(--text);
      border-color: var(--border-bright);
    }

    .internal-log-meta-line {
      font-size: 0.78rem;
      color: var(--text-muted);
      margin-bottom: 0.65rem;
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      gap: 0.4rem;
    }

    .internal-log-title {
      font-size: 1rem;
      font-weight: 700;
      color: #fff6dc;
      margin-bottom: 0.7rem;
    }

    .internal-log-body.collapsed {
      display: none;
    }

    .internal-log-footer {
      margin-top: 0.9rem;
      padding-top: 0.65rem;
      border-top: 1px solid rgba(242, 193, 78, 0.2);
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      gap: 0.45rem;
      font-size: 0.72rem;
      color: var(--text-muted);
    }

    /* Archive Search Console */
    .search-console {
      background: var(--surface);
      border: 1px solid var(--border-bright);
      padding: 1.25rem 1.4rem;
      margin-bottom: 1.5rem;
      box-shadow: 0 10px 26px rgba(0, 0, 0, 0.35);
    }

    .console-header {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 0.75rem;
      margin-bottom: 0.9rem;
    }

    .console-actions {
      display: flex;
      flex-wrap: wrap;
      gap: 0.45rem;
      align-items: center;
    }

    .console-title {
      font-size: 0.8rem;
      letter-spacing: 0.1em;
      text-transform: uppercase;
      color: var(--accent);
      font-weight: 700;
    }

    .quick-jump-btn {
      background: var(--cyan-dim);
      color: var(--cyan);
      border: 1px solid rgba(95, 215, 230, 0.45);
      font-family: var(--mono);
      font-size: 0.74rem;
      padding: 0.3rem 0.7rem;
      cursor: pointer;
      letter-spacing: 0.04em;
      transition: background 0.15s ease, border-color 0.15s ease;
    }

    .quick-jump-btn:hover {
      background: rgba(95, 215, 230, 0.22);
      border-color: var(--cyan);
    }

    .search-input-row {
      display: flex;
      gap: 0.5rem;
      margin-bottom: 0.9rem;
      position: relative;
    }

    .search-input-wrap {
      flex: 1;
      position: relative;
      display: flex;
      align-items: center;
    }

    .search-prompt {
      position: absolute;
      left: 0.85rem;
      color: var(--accent);
      font-weight: 700;
      pointer-events: none;
      font-size: 0.92rem;
    }

    .search-input {
      width: 100%;
      background: var(--inset);
      color: var(--heading);
      border: 1px solid var(--border-bright);
      font-family: var(--mono);
      font-size: 0.9rem;
      padding: 0.7rem 2.4rem 0.7rem 2.1rem;
      outline: none;
      transition: border-color 0.15s ease, box-shadow 0.15s ease;
    }

    .search-input:focus {
      border-color: var(--accent);
      box-shadow: 0 0 0 2px rgba(69, 230, 168, 0.16);
    }

    .search-input::placeholder {
      color: #5b786d;
    }

    .clear-query-btn {
      position: absolute;
      right: 0.55rem;
      background: transparent;
      border: none;
      color: var(--text-muted);
      font-family: var(--mono);
      font-size: 0.85rem;
      cursor: pointer;
      padding: 0.2rem 0.4rem;
      display: none;
    }

    .clear-query-btn.visible {
      display: inline-block;
    }

    .clear-query-btn:hover {
      color: var(--heading);
    }

    .filter-section-label {
      font-size: 0.7rem;
      text-transform: uppercase;
      letter-spacing: 0.09em;
      color: var(--text-muted);
      margin-bottom: 0.45rem;
      display: block;
    }

    .epoch-pills {
      display: flex;
      flex-wrap: wrap;
      gap: 0.42rem;
      margin-bottom: 0.95rem;
    }

    .pill-btn {
      background: var(--surface-alt);
      color: var(--text-muted);
      border: 1px solid var(--border);
      font-family: var(--mono);
      font-size: 0.75rem;
      padding: 0.34rem 0.65rem;
      cursor: pointer;
      transition: all 0.15s ease;
      display: inline-flex;
      align-items: center;
      gap: 0.35rem;
    }

    .pill-btn:hover {
      border-color: var(--border-bright);
      color: var(--text);
      background: var(--surface-hover);
    }

    .pill-btn.active {
      background: var(--accent-dim);
      border-color: var(--accent);
      color: var(--accent);
      font-weight: 700;
    }

    .pill-count {
      font-size: 0.68rem;
      opacity: 0.8;
    }

    .controls-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(165px, 1fr));
      gap: 0.65rem;
      margin-bottom: 0.95rem;
    }

    .control-field {
      display: flex;
      flex-direction: column;
      gap: 0.25rem;
    }

    .control-field label {
      font-size: 0.69rem;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      color: var(--text-muted);
    }

    .control-select,
    .control-date {
      background: var(--inset);
      color: var(--text);
      border: 1px solid var(--border);
      font-family: var(--mono);
      font-size: 0.8rem;
      padding: 0.45rem 0.6rem;
      outline: none;
      color-scheme: dark;
    }

    .control-select:focus,
    .control-date:focus {
      border-color: var(--accent);
    }

    .filter-actions-row {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: flex-end;
      gap: 0.4rem;
      padding-top: 0.75rem;
      border-top: 1px dashed var(--border);
    }

    .reset-btn {
      margin-left: auto;
      background: transparent;
      color: var(--inference);
      border: 1px solid rgba(242, 193, 78, 0.4);
      font-family: var(--mono);
      font-size: 0.72rem;
      padding: 0.24rem 0.65rem;
      cursor: pointer;
    }

    .reset-btn:hover {
      background: var(--inference-bg);
      border-color: var(--inference);
    }

    .epoch-banner {
      background: var(--surface-alt);
      border: 1px solid var(--border-bright);
      border-left: 3px solid var(--cyan);
      padding: 0.95rem 1.15rem;
      margin-bottom: 1.15rem;
      display: none;
    }

    .epoch-banner.visible {
      display: block;
    }

    .epoch-banner-title {
      font-size: 0.9rem;
      font-weight: 700;
      color: var(--cyan);
      margin-bottom: 0.25rem;
    }

    .epoch-banner-subject {
      font-size: 0.84rem;
      color: var(--text-muted);
    }

    .feed-section-header {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: baseline;
      gap: 0.5rem;
      border-bottom: 1px solid var(--border);
      padding-bottom: 0.55rem;
      margin-bottom: 1.2rem;
      font-size: 0.8rem;
      letter-spacing: 0.06em;
      color: var(--text-muted);
      text-transform: uppercase;
    }

    .results-count strong {
      color: var(--accent);
    }

    .intercept-feed {
      display: flex;
      flex-direction: column;
      gap: 1.15rem;
    }

    .intercept-card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-left: 3px solid var(--accent);
      padding: 1.25rem 1.45rem;
      transition: border-color 0.2s ease;
    }

    .intercept-card:hover {
      border-color: var(--border-bright);
    }

    .intercept-card.kind-internal_log {
      border-left-color: var(--inference);
      background: linear-gradient(90deg, rgba(242, 193, 78, 0.045), var(--surface) 38%);
    }

    .intercept-card.kind-protocol {
      border-left-color: var(--cyan);
      border-top: 1px solid var(--border-bright);
      background: linear-gradient(90deg, rgba(95, 215, 230, 0.05), var(--surface) 38%);
    }

    .card-meta {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 0.5rem;
      padding-bottom: 0.7rem;
      margin-bottom: 0.9rem;
      border-bottom: 1px dashed var(--border);
      font-size: 0.78rem;
    }

    .meta-left {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 0.45rem;
    }

    .log-id {
      background: var(--accent-dim);
      color: var(--accent);
      border: 1px solid var(--border-bright);
      padding: 0.14rem 0.48rem;
      font-weight: 700;
      letter-spacing: 0.05em;
    }

    .kind-protocol .log-id {
      background: var(--cyan-dim);
      color: var(--cyan);
      border-color: rgba(95, 215, 230, 0.35);
    }

    .kind-internal_log .log-id {
      background: var(--inference-bg);
      color: var(--inference);
      border-color: rgba(242, 193, 78, 0.4);
    }

    .kind-badge {
      font-size: 0.68rem;
      text-transform: uppercase;
      letter-spacing: 0.07em;
      padding: 0.14rem 0.42rem;
      border: 1px solid var(--border);
      color: var(--text-muted);
    }

    .log-time {
      color: var(--text-muted);
      letter-spacing: 0.03em;
    }

    .card-context {
      font-size: 0.76rem;
      color: var(--text-muted);
      margin-bottom: 0.55rem;
      display: flex;
      flex-wrap: wrap;
      gap: 0.4rem;
      align-items: center;
    }

    .card-title {
      font-size: 0.96rem;
      font-weight: 700;
      color: var(--heading);
      margin-bottom: 0.65rem;
    }

    .intercept-para {
      font-size: 0.92rem;
      margin-bottom: 0.85rem;
      color: var(--text);
      white-space: pre-line;
    }

    .intercept-para:last-child {
      margin-bottom: 0;
    }

    .inference-para {
      background: rgba(242, 193, 78, 0.045);
      border-left: 2px solid var(--inference);
      padding: 0.65rem 0.85rem;
    }

    .inference-tag {
      display: inline-block;
      color: var(--inference);
      background: var(--inference-bg);
      padding: 0.02rem 0.35rem;
      border-radius: 2px;
      font-weight: 700;
      font-size: 0.85em;
      letter-spacing: 0.02em;
    }

    mark.search-hit {
      background: var(--hit-bg);
      color: var(--hit-text);
      padding: 0 0.15rem;
      border-radius: 2px;
    }

    .card-tags {
      display: flex;
      flex-wrap: wrap;
      gap: 0.35rem;
      margin-top: 0.85rem;
    }

    .signals-block {
      margin-top: 0.95rem;
      padding-top: 0.8rem;
      border-top: 1px solid var(--border);
    }

    .signals-heading {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 0.45rem;
      font-size: 0.72rem;
      letter-spacing: 0.1em;
      color: var(--accent);
      margin-bottom: 0.4rem;
      font-weight: 700;
    }
    .signal-meter {
      display: inline-flex;
      align-items: center;
      gap: 0.42rem;
      font-size: 0.66rem;
      letter-spacing: 0.06em;
      color: var(--text-muted);
      font-weight: 600;
      text-transform: uppercase;
    }
    .sig-bars {
      display: inline-flex;
      align-items: flex-end;
      gap: 2px;
      height: 12px;
    }
    .sig-bars i {
      display: block;
      width: 3px;
      border-radius: 1px;
      background: var(--border-bright);
    }
    .sig-bars i:nth-child(1) { height: 4px; }
    .sig-bars i:nth-child(2) { height: 7px; }
    .sig-bars i:nth-child(3) { height: 10px; }
    .sig-bars i:nth-child(4) { height: 12px; }
    .sig-bars i.on {
      background: var(--accent);
      box-shadow: 0 0 5px var(--accent-dim);
    }
    .hud-frame {
      position: relative;
    }
    .hud-frame::before,
    .hud-frame::after {
      content: "";
      position: absolute;
      width: 9px;
      height: 9px;
      pointer-events: none;
      border-color: var(--accent);
      opacity: 0.55;
    }
    .hud-frame::before {
      bottom: -1px;
      left: -1px;
      border-bottom: 2px solid var(--accent);
      border-left: 2px solid var(--accent);
    }
    .hud-frame::after {
      bottom: -1px;
      right: -1px;
      border-bottom: 2px solid var(--accent);
      border-right: 2px solid var(--accent);
    }
    /* Mission Control Sol-3 Orbital Track Instrument */
    .orbit-card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-top: 2px solid var(--cyan);
      padding: 0.9rem 1rem;
    }
    .orbit-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 0.4rem;
      margin-bottom: 0.5rem;
      font-size: 0.68rem;
      letter-spacing: 0.09em;
      text-transform: uppercase;
      color: var(--cyan);
      font-weight: 700;
    }
    .orbit-header-right {
      display: inline-flex;
      align-items: center;
      gap: 0.35rem;
    }
    .orbit-num {
      font-size: 0.62rem;
      color: var(--text-muted);
      font-weight: 600;
      letter-spacing: 0.05em;
    }
    .orbit-phase-badge {
      font-size: 0.6rem;
      letter-spacing: 0.08em;
      padding: 0.1rem 0.4rem;
      border: 1px solid var(--border-bright);
      background: var(--accent-dim);
      color: var(--accent);
      font-weight: 700;
    }
    .orbit-phase-badge.eclipse {
      background: var(--cyan-dim);
      color: var(--cyan);
    }
    .orbit-svg-wrap {
      background: radial-gradient(ellipse at 50% 45%, var(--surface-alt) 0%, var(--inset) 85%);
      border: 1px solid var(--border-bright);
      padding: 0;
      margin-bottom: 0.5rem;
      overflow: hidden;
      position: relative;
      cursor: crosshair;
    }
    .orbit-svg {
      display: block;
      width: 100%;
      height: auto;
    }
    .orbit-land {
      fill: var(--surface-hover);
      stroke: var(--border-bright);
      stroke-width: 0.65;
      stroke-linejoin: round;
    }
    .orbit-grid {
      stroke: var(--border);
      stroke-width: 0.4;
      fill: none;
      opacity: 0.6;
    }
    .orbit-equator {
      stroke: var(--border-bright);
      stroke-width: 0.6;
      stroke-dasharray: 3 3;
      opacity: 0.78;
    }
    .orbit-tropic {
      stroke: var(--border);
      stroke-width: 0.38;
      stroke-dasharray: 2 3;
      opacity: 0.5;
    }
    .orbit-label {
      fill: var(--text-muted);
      font-family: var(--mono);
      font-size: 5.5px;
      letter-spacing: 0.06em;
      opacity: 0.75;
      user-select: none;
    }
    .orbit-twilight {
      fill: rgba(2, 6, 14, 0.22);
      stroke: var(--cyan);
      stroke-opacity: 0.28;
      stroke-width: 0.55;
    }
    .orbit-night {
      fill: rgba(2, 5, 12, 0.34);
      stroke: none;
    }
    :root[data-theme="manual"] .orbit-svg-wrap {
      background: radial-gradient(ellipse at 50% 45%, #edf4f1 0%, #dce7e2 90%);
    }
    :root[data-theme="manual"] .orbit-land {
      fill: #c7d6ce;
      stroke: #6f8a7d;
    }
    :root[data-theme="manual"] .orbit-twilight {
      fill: rgba(12, 28, 38, 0.11);
      stroke: rgba(6, 90, 112, 0.35);
    }
    :root[data-theme="manual"] .orbit-night {
      fill: rgba(12, 24, 34, 0.16);
    }
    :root[data-theme="manual"] .orbit-path-next,
    :root[data-theme="manual"] .orbit-sat-group {
      filter: none;
    }
    .orbit-sun-ring {
      fill: none;
      stroke: var(--inference);
      stroke-width: 0.65;
      opacity: 0.65;
    }
    .orbit-sun-dot {
      fill: var(--inference);
      opacity: 0.9;
    }
    .orbit-footprint {
      fill: var(--accent-dim);
      stroke: var(--accent);
      stroke-width: 0.75;
      stroke-dasharray: 2.5 2;
      opacity: 0.9;
    }
    .orbit-nadir {
      fill: none;
      stroke: var(--accent);
      stroke-width: 0.6;
      opacity: 0.65;
    }
    .orbit-path-past {
      fill: none;
      stroke: var(--cyan);
      stroke-width: 1.05;
      stroke-dasharray: 2.5 2.5;
      opacity: 0.62;
    }
    .orbit-path-next {
      fill: none;
      stroke: var(--accent);
      stroke-width: 1.5;
      opacity: 0.95;
      filter: url(#orb-glow);
    }
    .orbit-tick-dot {
      fill: var(--surface);
      stroke: var(--accent);
      stroke-width: 0.9;
    }
    .orbit-tick-label {
      fill: var(--accent);
      font-family: var(--mono);
      font-size: 5.5px;
      font-weight: 700;
      letter-spacing: 0.04em;
      user-select: none;
    }
    .orbit-sat-group {
      filter: url(#orb-glow);
    }
    .orbit-sat-ping {
      fill: none;
      stroke: var(--inference);
      stroke-width: 0.9;
      opacity: 0.75;
      transform-box: fill-box;
      transform-origin: center;
      animation: orbit-ping 2.8s ease-out infinite;
    }
    @keyframes orbit-ping {
      0% { transform: scale(0.7); opacity: 0.85; }
      100% { transform: scale(2.4); opacity: 0; }
    }
    @media (prefers-reduced-motion: reduce) {
      .orbit-sat-ping { animation: none; opacity: 0.45; }
    }
    .orbit-sat-chevron {
      fill: var(--inference);
      stroke: var(--bg);
      stroke-width: 0.45;
    }
    .orbit-sat-ring {
      fill: none;
      stroke: var(--inference);
      stroke-width: 0.95;
      opacity: 0.85;
    }
    .orbit-hover-cross {
      stroke: var(--cyan);
      stroke-width: 0.45;
      stroke-dasharray: 2 2;
      opacity: 0;
      pointer-events: none;
    }
    .orbit-svg-wrap.hovering .orbit-hover-cross {
      opacity: 0.65;
    }
    .orbit-meta-rows {
      display: flex;
      flex-direction: column;
      gap: 0.24rem;
    }
    .orbit-footer {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 0.25rem 0.5rem;
      font-size: 0.66rem;
      letter-spacing: 0.04em;
      color: var(--text-muted);
    }
    .orbit-footer strong {
      color: var(--heading);
      font-weight: 600;
    }
    .orbit-sector {
      color: var(--accent);
      font-weight: 700;
      letter-spacing: 0.06em;
      text-transform: uppercase;
      font-size: 0.64rem;
    }

    .signals-list {
      list-style: none;
      display: flex;
      flex-direction: column;
      gap: 0.3rem;
      font-size: 0.8rem;
    }

    .signals-list li {
      color: var(--text-muted);
      word-break: break-word;
    }

    .sig-outlet {
      color: var(--text);
      font-weight: 600;
    }

    .signals-list a {
      color: var(--link);
      text-decoration: none;
    }

    .signals-list a:hover {
      text-decoration: underline;
    }

    .pagination-bar {
      display: flex;
      flex-wrap: wrap;
      justify-content: center;
      gap: 0.75rem;
      margin-top: 1.5rem;
    }

    .load-more-btn {
      background: var(--surface-alt);
      color: var(--accent);
      border: 1px solid var(--border-bright);
      font-family: var(--mono);
      font-size: 0.82rem;
      padding: 0.6rem 1.25rem;
      cursor: pointer;
      letter-spacing: 0.05em;
      text-transform: uppercase;
    }

    .load-more-btn:hover {
      background: var(--accent-dim);
      border-color: var(--accent);
    }

    .empty-state {
      color: var(--text-muted);
      text-align: center;
      padding: 2.5rem 1.5rem;
    }

    .station-footer {
      margin-top: 2.5rem;
      padding-top: 1rem;
      border-top: 1px solid var(--border);
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      gap: 0.5rem;
      font-size: 0.76rem;
      color: var(--text-muted);
    }

    .station-footer a {
      color: var(--accent);
      text-decoration: none;
    }

    .station-footer a:hover {
      text-decoration: underline;
    }

    .header-utilities {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 0.5rem;
    }

    .util-btn {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      height: 28px;
      line-height: 1;
      background: var(--surface-alt);
      color: var(--accent);
      border: 1px solid var(--border-bright);
      font-family: var(--mono);
      font-size: 0.72rem;
      padding: 0 0.65rem;
      cursor: pointer;
      text-decoration: none;
      white-space: nowrap;
      letter-spacing: 0.05em;
      text-transform: uppercase;
      transition: background 0.15s ease, border-color 0.15s ease;
    }

    .util-btn:hover {
      background: var(--accent-dim);
      border-color: var(--accent);
    }

    .view-switcher {
      display: inline-flex;
      border: 1px solid var(--border-bright);
      background: var(--inset);
    }

    .view-btn {
      background: transparent;
      color: var(--text-muted);
      border: none;
      font-family: var(--mono);
      font-size: 0.73rem;
      padding: 0.28rem 0.65rem;
      cursor: pointer;
      text-transform: uppercase;
      letter-spacing: 0.05em;
    }

    .view-btn.active {
      background: var(--accent-dim);
      color: var(--accent);
      font-weight: 700;
    }

    .meta-right {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 0.4rem;
    }

    .log-time {
      white-space: nowrap;
    }

    .share-btn {
      display: inline-flex;
      align-items: center;
      background: transparent;
      color: var(--text-muted);
      border: 1px solid var(--border);
      font-family: var(--mono);
      font-size: 0.68rem;
      line-height: 1;
      padding: 0.24rem 0.48rem;
      cursor: pointer;
      white-space: nowrap;
      text-transform: uppercase;
      letter-spacing: 0.04em;
    }

    .share-btn:hover {
      border-color: var(--accent);
      color: var(--accent);
    }

    .log-id-btn {
      cursor: pointer;
      font-family: var(--mono);
      font-size: inherit;
    }

    .topic-badge {
      font-size: 0.68rem;
      color: var(--accent);
      background: var(--accent-dim);
      border: 1px solid var(--border-bright);
      padding: 0.1rem 0.42rem;
      cursor: pointer;
      font-family: var(--mono);
    }

    .topic-badge:hover {
      border-color: var(--accent);
      background: var(--accent-dim);
    }

    .focus-banner {
      background: var(--accent-dim);
      border: 1px solid var(--accent);
      padding: 0.7rem 1rem;
      margin-bottom: 1.15rem;
      display: none;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 0.6rem;
      font-size: 0.82rem;
      color: var(--heading);
    }

    .focus-banner.visible {
      display: flex;
    }

    /* Daily Briefing Grouped View */
    .briefing-day {
      background: var(--surface);
      border: 1px solid var(--border-bright);
      border-top: 2px solid var(--accent);
      padding: 1.15rem 1.35rem;
    }

    .briefing-day-header {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 0.5rem;
      padding-bottom: 0.7rem;
      margin-bottom: 0.85rem;
      border-bottom: 1px dashed var(--border);
    }

    .briefing-day-title {
      font-size: 0.96rem;
      font-weight: 700;
      color: var(--heading);
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 0.5rem;
    }

    .briefing-headlines {
      list-style: none;
      display: flex;
      flex-direction: column;
      gap: 0.4rem;
      margin-bottom: 0.85rem;
      font-size: 0.85rem;
    }

    .briefing-headlines li {
      color: var(--text);
      padding-left: 0.9rem;
      position: relative;
    }

    .briefing-headlines li::before {
      content: "›";
      position: absolute;
      left: 0;
      color: var(--accent);
      font-weight: 700;
    }

    .briefing-hl-code {
      color: var(--accent);
      font-size: 0.76rem;
      margin-right: 0.4rem;
    }

    .briefing-entries {
      display: flex;
      flex-direction: column;
      gap: 0.9rem;
      margin-top: 0.9rem;
      padding-top: 0.9rem;
      border-top: 1px solid var(--border);
    }

    .briefing-entries.collapsed {
      display: none;
    }

    /* Taxonomy Hover Tooltips */
    .tax-term {
      border-bottom: 1px dotted var(--cyan);
      color: #e6f7f2;
      position: relative;
      cursor: help;
    }

    .tax-term:hover::after,
    .tax-term:focus::after {
      content: attr(data-def);
      position: absolute;
      left: 0;
      bottom: calc(100% + 6px);
      width: max-content;
      max-width: 280px;
      background: var(--inset);
      color: #e8faf4;
      border: 1px solid var(--cyan);
      padding: 0.45rem 0.65rem;
      font-size: 0.74rem;
      line-height: 1.4;
      z-index: 40;
      box-shadow: 0 8px 20px rgba(0, 0, 0, 0.6);
      pointer-events: none;
      white-space: normal;
    }

    /* Glossary Modal */
    .modal-backdrop {
      position: fixed;
      inset: 0;
      background: rgba(3, 6, 5, 0.82);
      display: none;
      align-items: center;
      justify-content: center;
      padding: 1.5rem 1rem;
      z-index: 100;
    }

    .modal-backdrop.open {
      display: flex;
    }

    .glossary-modal {
      background: var(--surface);
      border: 1px solid var(--border-bright);
      border-top: 3px solid var(--accent);
      max-width: 760px;
      width: 100%;
      max-height: calc(100vh - 3rem);
      overflow-y: auto;
      padding: 1.4rem 1.6rem;
      box-shadow: 0 18px 48px rgba(0, 0, 0, 0.7);
      scrollbar-width: thin;
      scrollbar-color: var(--border-bright) var(--bg);
    }

    .glossary-modal::-webkit-scrollbar,
    .epoch-pills::-webkit-scrollbar {
      width: 6px;
      height: 6px;
    }

    .glossary-modal::-webkit-scrollbar-track,
    .epoch-pills::-webkit-scrollbar-track {
      background: var(--bg);
    }

    .glossary-modal::-webkit-scrollbar-thumb,
    .epoch-pills::-webkit-scrollbar-thumb {
      background: var(--border-bright);
      border-radius: 3px;
    }

    .glossary-modal-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 0.75rem;
      padding-bottom: 0.75rem;
      margin-bottom: 1rem;
      border-bottom: 1px solid var(--border);
    }

    .glossary-modal-title {
      font-size: 1rem;
      font-weight: 700;
      color: var(--accent);
      letter-spacing: 0.06em;
      text-transform: uppercase;
    }

    .glossary-intro {
      font-size: 0.85rem;
      color: var(--text-muted);
      margin-bottom: 1rem;
    }

    .glossary-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
      gap: 0.7rem;
      margin-bottom: 1rem;
    }

    .glossary-item {
      background: var(--surface-alt);
      border: 1px solid var(--border);
      padding: 0.7rem 0.85rem;
    }

    .glossary-term {
      font-size: 0.84rem;
      font-weight: 700;
      color: var(--cyan);
      margin-bottom: 0.15rem;
    }

    .glossary-equiv {
      font-size: 0.72rem;
      color: var(--inference);
      text-transform: uppercase;
      letter-spacing: 0.05em;
      margin-bottom: 0.25rem;
    }

    .glossary-desc {
      font-size: 0.8rem;
      color: var(--text);
    }

    /* Reader Preferences Bar */
    .reader-prefs-bar {
      display: none;
      flex-wrap: wrap;
      align-items: center;
      gap: 0.65rem;
      margin-top: 0.9rem;
      padding-top: 0.85rem;
      border-top: 1px dashed var(--border);
      font-size: 0.74rem;
      color: var(--text-muted);
    }

    .reader-prefs-bar.open {
      display: flex;
    }

    .pref-group {
      display: inline-flex;
      align-items: center;
      gap: 0.35rem;
    }

    .pref-btn {
      background: var(--inset);
      color: var(--text-muted);
      border: 1px solid var(--border);
      font-family: var(--mono);
      font-size: 0.71rem;
      padding: 0.22rem 0.55rem;
      cursor: pointer;
    }

    .pref-btn.active {
      background: var(--accent-dim);
      border-color: var(--accent);
      color: var(--accent);
      font-weight: 700;
    }

    /* Planetary Telemetry Visual Chart Panel */
    .telemetry-panel {
      display: none;
      background: var(--surface);
      border: 1px solid var(--border-bright);
      border-top: 3px solid var(--cyan);
      padding: 1.25rem 1.45rem;
      margin-bottom: 1.5rem;
      box-shadow: 0 10px 26px rgba(0, 0, 0, 0.35);
    }

    .telemetry-panel.open {
      display: block;
    }

    .telemetry-panel-header {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 0.5rem;
      padding-bottom: 0.7rem;
      margin-bottom: 0.9rem;
      border-bottom: 1px dashed var(--border);
    }

    .telemetry-panel-title {
      font-size: 0.78rem;
      letter-spacing: 0.1em;
      text-transform: uppercase;
      color: var(--cyan);
      font-weight: 700;
    }

    .telemetry-legend {
      display: flex;
      flex-wrap: wrap;
      gap: 0.45rem;
      margin-bottom: 0.95rem;
    }

    .legend-pill {
      display: inline-flex;
      align-items: center;
      gap: 0.38rem;
      background: var(--surface-alt);
      border: 1px solid var(--border);
      color: var(--text);
      font-family: var(--mono);
      font-size: 0.71rem;
      padding: 0.22rem 0.55rem;
      cursor: pointer;
    }

    .legend-pill:hover {
      border-color: var(--border-bright);
    }

    .legend-dot {
      width: 9px;
      height: 9px;
      border-radius: 2px;
      display: inline-block;
    }

    .telemetry-chart {
      display: flex;
      flex-direction: column;
      gap: 0.55rem;
    }

    .chart-row {
      display: grid;
      grid-template-columns: 138px 1fr 48px;
      align-items: center;
      gap: 0.65rem;
      background: transparent;
      border: 1px solid transparent;
      padding: 0.28rem 0.4rem;
      cursor: pointer;
      text-align: left;
      font-family: var(--mono);
      color: var(--text);
      transition: background 0.15s ease, border-color 0.15s ease;
    }

    .chart-row:hover {
      background: var(--surface-alt);
      border-color: var(--border-bright);
    }

    .chart-label {
      font-size: 0.76rem;
      color: var(--text);
      white-space: nowrap;
    }

    .chart-bar-track {
      height: 18px;
      background: var(--inset);
      border: 1px solid var(--border);
      display: flex;
      overflow: hidden;
    }

    .chart-seg {
      height: 100%;
      transition: opacity 0.15s ease;
    }

    .chart-seg:hover {
      opacity: 0.85;
    }

    .chart-count {
      font-size: 0.74rem;
      color: var(--text-muted);
      text-align: right;
    }

    /* Weekly Email Dispatch Bar */
    .subscribe-panel {
      background: linear-gradient(135deg, rgba(69, 230, 168, 0.06), var(--surface) 48%);
      border: 1px solid var(--border-bright);
      border-left: 3px solid var(--accent);
      padding: 1.05rem 1.3rem;
      margin-bottom: 1.5rem;
    }

    .subscribe-header {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: baseline;
      gap: 0.45rem;
      margin-bottom: 0.55rem;
    }

    .subscribe-kicker {
      font-size: 0.74rem;
      letter-spacing: 0.1em;
      text-transform: uppercase;
      color: var(--accent);
      font-weight: 700;
    }

    .subscribe-note {
      font-size: 0.72rem;
      color: var(--text-muted);
    }

    .subscribe-desc {
      font-size: 0.83rem;
      color: var(--text);
      margin-bottom: 0.75rem;
    }

    .subscribe-form {
      display: flex;
      flex-wrap: wrap;
      gap: 0.5rem;
      align-items: center;
    }

    .subscribe-input {
      flex: 1;
      min-width: 220px;
      background: var(--inset);
      color: var(--heading);
      border: 1px solid var(--border-bright);
      font-family: var(--mono);
      font-size: 0.84rem;
      padding: 0.54rem 0.75rem;
      outline: none;
    }

    .subscribe-input:focus {
      border-color: var(--accent);
      box-shadow: 0 0 0 2px rgba(69, 230, 168, 0.16);
    }

    .subscribe-input::placeholder {
      color: #5b786d;
    }

    .subscribe-submit {
      background: var(--accent-dim);
      color: var(--accent);
      border: 1px solid var(--accent);
      font-family: var(--mono);
      font-size: 0.78rem;
      font-weight: 700;
      padding: 0.55rem 1.05rem;
      cursor: pointer;
      letter-spacing: 0.06em;
      text-transform: uppercase;
      transition: background 0.15s ease;
    }

    .subscribe-submit:hover {
      background: rgba(69, 230, 168, 0.24);
    }

    .subscribe-submit:disabled {
      opacity: 0.55;
      cursor: wait;
    }

    .subscribe-hp {
      position: absolute;
      left: -9999px;
      width: 1px;
      height: 1px;
      opacity: 0;
      pointer-events: none;
    }

    .subscribe-status {
      margin-top: 0.55rem;
      font-size: 0.78rem;
      min-height: 1.1em;
    }

    .subscribe-status.ok { color: var(--accent); }
    .subscribe-status.err { color: #f28b82; }

    /* On This Day Panel */
    .otd-panel {
      background: linear-gradient(135deg, rgba(95, 215, 230, 0.055), var(--surface) 45%);
      border: 1px solid rgba(95, 215, 230, 0.34);
      border-left: 3px solid var(--cyan);
      padding: 1rem 1.3rem;
      margin-bottom: 1.5rem;
    }

    .otd-header {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 0.5rem;
      margin-bottom: 0.7rem;
    }

    .otd-kicker {
      font-size: 0.74rem;
      letter-spacing: 0.1em;
      text-transform: uppercase;
      color: var(--cyan);
      font-weight: 700;
    }

    .otd-list {
      list-style: none;
      display: flex;
      flex-direction: column;
      gap: 0.45rem;
    }

    .otd-list.collapsed {
      display: none;
    }

    .otd-item-btn {
      width: 100%;
      display: flex;
      flex-wrap: wrap;
      align-items: baseline;
      gap: 0.25rem 0.5rem;
      background: var(--surface-alt);
      border: 1px solid var(--border);
      padding: 0.55rem 0.75rem;
      text-align: left;
      cursor: pointer;
      font-family: var(--mono);
      color: var(--text);
      transition: border-color 0.15s ease, background 0.15s ease;
    }

    .otd-item-btn:hover {
      border-color: var(--cyan);
      background: var(--surface-hover);
    }

    .otd-year {
      color: var(--cyan);
      font-weight: 700;
      font-size: 0.75rem;
      white-space: nowrap;
    }

    .otd-code {
      color: var(--accent);
      font-size: 0.72rem;
      white-space: nowrap;
    }

    .otd-headline {
      font-size: 0.82rem;
      line-height: 1.42;
      color: var(--heading);
      flex: 1 1 100%;
    }

    /* Most Accessed Dossiers Panel */
    .popular-panel {
      background: linear-gradient(135deg, rgba(69, 230, 168, 0.055), var(--surface) 45%);
      border: 1px solid rgba(69, 230, 168, 0.34);
      border-left: 3px solid var(--accent);
      padding: 1rem 1.3rem;
      margin-bottom: 1.5rem;
    }

    .popular-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 0.5rem;
      margin-bottom: 0.55rem;
    }

    .popular-kicker {
      font-size: 0.74rem;
      letter-spacing: 0.1em;
      text-transform: uppercase;
      color: var(--accent);
      font-weight: 700;
    }

    .popular-total {
      font-size: 0.68rem;
      color: var(--text-muted);
      white-space: nowrap;
    }

    .popular-tabs {
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 0.3rem;
      margin-bottom: 0.7rem;
    }

    .pop-tab {
      background: var(--surface-alt);
      color: var(--text-muted);
      border: 1px solid var(--border);
      font-family: var(--mono);
      font-size: 0.68rem;
      font-weight: 600;
      letter-spacing: 0.05em;
      text-transform: uppercase;
      padding: 0.28rem 0.25rem;
      cursor: pointer;
      transition: border-color 0.15s ease, color 0.15s ease, background 0.15s ease;
    }

    .pop-tab:hover {
      border-color: var(--border-bright);
      color: var(--text);
    }

    .pop-tab.active {
      background: var(--accent-dim);
      border-color: var(--accent);
      color: var(--accent);
    }

    .popular-list {
      list-style: none;
      display: flex;
      flex-direction: column;
      gap: 0.45rem;
    }

    .pop-item-btn {
      width: 100%;
      display: flex;
      flex-wrap: wrap;
      align-items: baseline;
      gap: 0.22rem 0.45rem;
      background: var(--surface-alt);
      border: 1px solid var(--border);
      padding: 0.52rem 0.7rem;
      text-align: left;
      cursor: pointer;
      font-family: var(--mono);
      color: var(--text);
      transition: border-color 0.15s ease, background 0.15s ease;
    }

    .pop-item-btn:hover {
      border-color: var(--accent);
      background: var(--surface-hover);
    }

    .pop-rank {
      color: var(--inference);
      font-weight: 700;
      font-size: 0.72rem;
      white-space: nowrap;
    }

    .pop-code {
      color: var(--accent);
      font-size: 0.71rem;
      white-space: nowrap;
    }

    .pop-count {
      margin-left: auto;
      font-size: 0.68rem;
      color: var(--text-muted);
      white-space: nowrap;
    }

    .pop-headline {
      font-size: 0.8rem;
      line-height: 1.4;
      color: var(--heading);
      flex: 1 1 100%;
    }

    .pop-empty {
      font-size: 0.76rem;
      color: var(--text-muted);
      padding: 0.4rem 0.2rem;
    }

    .chart-header-row {
      display: grid;
      grid-template-columns: 150px 1fr 48px;
      gap: 0.65rem;
      font-size: 0.68rem;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      color: var(--text-muted);
      padding: 0 0.25rem 0.3rem;
      border-bottom: 1px dashed var(--border);
      margin-bottom: 0.25rem;
    }

    .chart-header-row span:last-child {
      text-align: right;
    }

    .skip-link {
      position: absolute;
      left: -9999px;
      top: 0;
      background: var(--accent);
      color: #06100c;
      padding: 0.5rem 0.9rem;
      font-weight: 700;
      z-index: 100;
      text-decoration: none;
    }

    .skip-link:focus {
      left: 1rem;
      top: 1rem;
    }

    /* Accessible How It Works Strip */
    .how-it-works-panel {
      display: none;
      margin-top: 0.9rem;
      padding-top: 0.9rem;
      border-top: 1px dashed var(--border-bright);
    }

    .how-it-works-panel.open {
      display: block;
    }

    .how-it-works-grid {
      display: grid;
      grid-template-columns: repeat(4, minmax(0, 1fr));
      gap: 0.7rem;
    }

    .hiw-card {
      background: var(--inset);
      border: 1px solid var(--border);
      border-left: 2px solid var(--accent);
      border-radius: 6px;
      padding: 0.7rem 0.8rem;
    }

    .hiw-title {
      font-family: var(--mono);
      font-size: 0.72rem;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.06em;
      color: var(--accent);
      margin-bottom: 0.3rem;
    }

    .hiw-body {
      font-size: 0.82rem;
      line-height: 1.5;
      color: var(--text);
    }

    .hiw-body a {
      color: var(--link);
      text-decoration: none;
      border-bottom: 1px dotted var(--border-bright);
    }

    .hiw-body a:hover {
      border-bottom-color: var(--link);
    }

    /* Front Page: Rolling Last 24 Hours Header */
    .latest-section {
      margin-bottom: 1.35rem;
    }

    .latest-section-bar {
      display: flex;
      align-items: center;
      justify-content: space-between;
      flex-wrap: wrap;
      gap: 0.65rem;
      margin-bottom: 0.85rem;
      padding: 0.65rem 0.95rem;
      background: linear-gradient(90deg, var(--accent-dim), var(--surface));
      border: 1px solid var(--border-bright);
      border-left: 3px solid var(--accent);
      border-radius: 7px;
    }

    .latest-bar-left {
      display: flex;
      align-items: center;
      flex-wrap: wrap;
      gap: 0.55rem;
    }

    .latest-section-kicker {
      font-family: var(--mono);
      font-size: 0.76rem;
      font-weight: 700;
      letter-spacing: 0.09em;
      text-transform: uppercase;
      color: var(--heading);
      display: inline-flex;
      align-items: center;
      gap: 0.45rem;
    }

    .live-24h-pill {
      font-family: var(--mono);
      font-size: 0.71rem;
      color: var(--accent);
      background: var(--inset);
      border: 1px solid var(--border-bright);
      border-radius: 999px;
      padding: 0.16rem 0.58rem;
    }

    .latest-bar-actions {
      display: flex;
      align-items: center;
      gap: 0.45rem;
      flex-wrap: wrap;
    }

    /* Featured Directorate Briefing Showcase */
    .directorate-feature {
      margin-bottom: 1.35rem;
      padding: 1.15rem 1.25rem;
      background: linear-gradient(155deg, rgba(242, 193, 78, 0.09), var(--surface) 58%, rgba(95, 215, 230, 0.06));
      border: 1px solid rgba(242, 193, 78, 0.42);
      border-left: 3px solid var(--inference);
      border-radius: 8px;
    }

    .dir-feat-top {
      display: flex;
      align-items: center;
      justify-content: space-between;
      flex-wrap: wrap;
      gap: 0.5rem;
      margin-bottom: 0.55rem;
    }

    .dir-feat-eyebrow {
      display: flex;
      align-items: center;
      flex-wrap: wrap;
      gap: 0.45rem;
    }

    .dir-feat-kicker {
      font-family: var(--mono);
      font-size: 0.72rem;
      font-weight: 700;
      letter-spacing: 0.08em;
      text-transform: uppercase;
      color: var(--inference);
    }

    .dir-feat-id {
      font-family: var(--mono);
      font-size: 0.72rem;
      font-weight: 700;
      padding: 0.12rem 0.48rem;
      border-radius: 4px;
      background: var(--inference-bg);
      color: var(--inference);
      border: 1px solid rgba(242, 193, 78, 0.4);
    }

    .dir-feat-cycle,
    .dir-feat-date {
      font-family: var(--mono);
      font-size: 0.72rem;
      color: var(--text-muted);
    }

    .directorate-feature-title {
      font-size: 1.2rem;
      line-height: 1.32;
      color: var(--heading);
      margin-bottom: 0.55rem;
    }

    .directorate-feature-title a {
      color: inherit;
      text-decoration: none;
    }

    .directorate-feature-title a:hover {
      color: var(--inference);
    }

    .directorate-feature-thesis {
      font-size: 0.94rem;
      line-height: 1.62;
      color: var(--text);
      margin-bottom: 0.9rem;
    }

    .dir-feat-footer {
      display: flex;
      align-items: center;
      justify-content: space-between;
      flex-wrap: wrap;
      gap: 0.75rem;
      padding-top: 0.75rem;
      border-top: 1px dashed var(--border);
    }

    .dir-feat-chips {
      display: flex;
      align-items: center;
      flex-wrap: wrap;
      gap: 0.65rem;
    }

    .dir-feat-chip {
      font-family: var(--mono);
      font-size: 0.73rem;
      color: var(--text-muted);
    }

    .dir-feat-chip strong {
      color: var(--heading);
    }

    .dir-feat-actions {
      display: flex;
      align-items: center;
      flex-wrap: wrap;
      gap: 0.55rem;
    }

    .dir-feat-primary {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      min-height: 36px;
      padding: 0.42rem 0.85rem;
      border-radius: 5px;
      background: var(--inference);
      color: #0b0e0d;
      font-family: var(--mono);
      font-size: 0.75rem;
      font-weight: 700;
      text-decoration: none;
      letter-spacing: 0.04em;
    }

    .dir-feat-primary:hover {
      filter: brightness(1.08);
    }

    .dir-feat-secondary {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      min-height: 36px;
      padding: 0.42rem 0.78rem;
      border-radius: 5px;
      border: 1px solid var(--border-bright);
      background: var(--surface-alt);
      color: var(--text);
      font-family: var(--mono);
      font-size: 0.74rem;
      text-decoration: none;
    }

    .dir-feat-secondary:hover {
      border-color: var(--inference);
      color: var(--heading);
    }

    /* Refined Archive Section Header & Lazy Load Gate */
    .archive-section-head {
      display: flex;
      align-items: baseline;
      justify-content: space-between;
      flex-wrap: wrap;
      gap: 0.5rem;
      margin-bottom: 0.65rem;
    }

    .archive-section-title {
      font-family: var(--mono);
      font-size: 0.78rem;
      font-weight: 700;
      letter-spacing: 0.09em;
      text-transform: uppercase;
      color: var(--cyan);
    }

    .archive-section-sub {
      font-family: var(--mono);
      font-size: 0.72rem;
      color: var(--text-muted);
    }

    .archive-lazy-cta {
      display: flex;
      align-items: center;
      justify-content: space-between;
      flex-wrap: wrap;
      gap: 0.85rem;
      padding: 1.05rem 1.15rem;
      background: var(--surface);
      border: 1px dashed var(--border-bright);
      border-radius: 8px;
      margin-bottom: 1rem;
    }

    .archive-lazy-copy {
      display: flex;
      flex-direction: column;
      gap: 0.25rem;
    }

    .archive-lazy-copy strong {
      font-family: var(--mono);
      font-size: 0.84rem;
      color: var(--heading);
    }

    .archive-lazy-copy span {
      font-size: 0.82rem;
      color: var(--text-muted);
    }

    .explore-archive-btn {
      min-height: 40px;
      padding: 0.52rem 1rem;
      border-radius: 6px;
      border: 1px solid var(--accent);
      background: var(--accent-dim);
      color: var(--accent);
      font-family: var(--mono);
      font-size: 0.78rem;
      font-weight: 700;
      cursor: pointer;
      letter-spacing: 0.04em;
    }

    .explore-archive-btn:hover {
      background: var(--accent);
      color: #06100d;
    }

    /* Upgraded Subscribe Card + Daily/Weekly Cadence Selector */
    .subscribe-panel {
      border-color: var(--accent);
      box-shadow: 0 0 0 1px rgba(69, 230, 168, 0.14);
    }

    .subscribe-desc {
      font-size: 0.88rem;
      line-height: 1.56;
      color: var(--text);
      margin-bottom: 0.75rem;
    }

    .cadence-group {
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 0.35rem;
      margin-bottom: 0.65rem;
    }

    .cadence-btn {
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      gap: 0.1rem;
      padding: 0.45rem 0.35rem;
      min-height: 44px;
      border-radius: 6px;
      border: 1px solid var(--border-bright);
      background: var(--inset);
      color: var(--text-muted);
      font-family: var(--mono);
      font-size: 0.73rem;
      font-weight: 700;
      cursor: pointer;
      transition: border-color 0.15s ease, background 0.15s ease, color 0.15s ease;
    }

    .cadence-btn small {
      font-size: 0.63rem;
      font-weight: 400;
      color: var(--text-muted);
    }

    .cadence-btn.active {
      border-color: var(--accent);
      background: var(--accent-dim);
      color: var(--accent);
    }

    .cadence-btn.active small {
      color: var(--heading);
    }

    .subscribe-previews {
      display: flex;
      align-items: center;
      justify-content: space-between;
      flex-wrap: wrap;
      gap: 0.45rem;
      margin-top: 0.65rem;
      padding-top: 0.55rem;
      border-top: 1px dashed var(--border);
      font-family: var(--mono);
      font-size: 0.7rem;
      color: var(--text-muted);
    }

    .subscribe-previews a {
      color: var(--link);
      text-decoration: none;
    }

    .subscribe-previews a:hover {
      text-decoration: underline;
    }

    /* Refined Quick Orbital Jumps */
    .jump-list {
      display: flex;
      flex-direction: column;
      gap: 0.45rem;
    }

    .jump-item {
      display: flex;
      flex-direction: column;
      align-items: flex-start;
      gap: 0.14rem;
      width: 100%;
      text-align: left;
      padding: 0.55rem 0.7rem;
      border-radius: 6px;
      border: 1px solid var(--border);
      background: var(--inset);
      color: var(--heading);
      text-decoration: none;
      cursor: pointer;
      transition: border-color 0.15s ease, background 0.15s ease;
    }

    .jump-item:hover {
      border-color: var(--accent);
      background: var(--surface-hover);
    }

    .jump-item.jump-highlight {
      border-color: rgba(242, 193, 78, 0.45);
      background: linear-gradient(90deg, rgba(242, 193, 78, 0.08), var(--inset));
    }

    .jump-item.jump-highlight:hover {
      border-color: var(--inference);
    }

    .jump-label {
      font-family: var(--mono);
      font-size: 0.75rem;
      font-weight: 700;
      color: var(--heading);
      display: flex;
      align-items: center;
      justify-content: space-between;
      width: 100%;
      gap: 0.4rem;
    }

    .jump-tag {
      font-size: 0.66rem;
      color: var(--accent);
      font-weight: 700;
    }

    .jump-item.jump-highlight .jump-tag {
      color: var(--inference);
    }

    .jump-desc {
      font-size: 0.77rem;
      color: var(--text-muted);
      line-height: 1.38;
    }

    /* Mobile Top Menu Controls & Expandable Drawer (shown on <=980px) */
    .mobile-top-controls {
      display: none;
      align-items: center;
      gap: 0.45rem;
    }

    .mobile-menu-btn {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 0.35rem;
      min-height: 40px;
      padding: 0.35rem 0.78rem;
      border-radius: 5px;
      border: 1px solid var(--accent);
      background: var(--accent-dim);
      color: var(--accent);
      font-family: var(--mono);
      font-size: 0.76rem;
      font-weight: 700;
      letter-spacing: 0.04em;
      cursor: pointer;
    }

    .mobile-menu-btn.active {
      background: var(--accent);
      color: #06100d;
    }

    .mobile-nav-drawer {
      display: none;
      margin: 0.75rem 0 0.85rem;
      padding: 0.85rem;
      background: var(--inset);
      border: 1px solid var(--border-bright);
      border-left: 3px solid var(--accent);
      border-radius: 8px;
    }

    .mobile-nav-drawer.open {
      display: block;
    }

    .mobile-nav-section-label {
      font-family: var(--mono);
      font-size: 0.68rem;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.09em;
      color: var(--text-muted);
      margin-bottom: 0.45rem;
    }

    .mobile-nav-grid {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 0.45rem;
      margin-bottom: 0.85rem;
    }

    .mobile-nav-btn {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      text-align: center;
      min-height: 44px;
      padding: 0.45rem 0.6rem;
      border-radius: 6px;
      border: 1px solid var(--border-bright);
      background: var(--surface);
      color: var(--heading);
      font-family: var(--mono);
      font-size: 0.74rem;
      font-weight: 600;
      text-decoration: none;
      cursor: pointer;
    }

    .mobile-nav-btn:hover,
    .mobile-nav-btn:active {
      border-color: var(--accent);
      color: var(--accent);
    }

    .mobile-nav-btn.primary {
      border-color: rgba(242, 193, 78, 0.55);
      background: var(--inference-bg);
      color: var(--inference);
    }

    .mobile-nav-btn.accent {
      border-color: var(--accent);
      background: var(--accent-dim);
      color: var(--accent);
    }

    .mobile-nav-jumps {
      display: flex;
      flex-direction: column;
      gap: 0.4rem;
    }

    .mobile-nav-jumps .jump-item {
      min-height: 44px;
      padding: 0.5rem 0.65rem;
    }

    /* Mobile Inline Conversion Block (hidden on desktop where right sidebar is sticky) */
    .mobile-inline-conversion {
      display: none;
      margin-bottom: 1.25rem;
    }

    @media (max-width: 980px) {
      .workspace-grid {
        grid-template-columns: 1fr;
      }

      .orbital-sidebar {
        position: static;
      }

      .header-utilities {
        display: none;
      }

      .mobile-top-controls {
        display: inline-flex;
      }

      .mobile-inline-conversion {
        display: block;
      }

      .orbital-sidebar #subscribe-panel,
      .orbital-sidebar #sidebar-quick-jumps {
        display: none;
      }

      .how-it-works-grid {
        grid-template-columns: repeat(2, minmax(0, 1fr));
      }
    }

    @media (max-width: 640px) {
      body {
        padding: 0.85rem 0.65rem 2.5rem;
      }

      .station-header,
      .search-console,
      .intercept-card,
      .directorate-feature {
        padding: 0.95rem;
      }

      .station-title {
        font-size: 1.25rem;
      }

      .station-subtitle {
        font-size: 0.92rem;
        line-height: 1.56;
      }

      .telemetry-secondary {
        display: none;
      }

      .how-it-works-grid {
        grid-template-columns: 1fr;
      }

      .intercept-para {
        font-size: 0.98rem;
        line-height: 1.7;
      }

      .card-title {
        font-size: 1.08rem;
      }

      .reset-btn {
        margin-left: 0;
      }

      .chart-row,
      .chart-header-row {
        grid-template-columns: 112px 1fr 42px;
        gap: 0.45rem;
      }

      .status-bar {
        font-size: 0.71rem;
        gap: 0.45rem;
        flex-wrap: nowrap;
      }

      .status-indicator {
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
      }

      .util-btn,
      .pill-btn,
      .control-select,
      .control-date,
      .share-btn,
      .subscribe-submit,
      .explore-archive-btn,
      .dir-feat-primary,
      .dir-feat-secondary,
      .mobile-menu-btn {
        min-height: 44px;
      }

      .meta-right {
        width: 100%;
        justify-content: flex-start;
      }

      .epoch-pills {
        flex-wrap: nowrap;
        overflow-x: auto;
        padding-bottom: 0.4rem;
        scrollbar-width: thin;
        scrollbar-color: var(--border-bright) var(--bg);
        -webkit-overflow-scrolling: touch;
      }

      .pill-btn {
        flex-shrink: 0;
        white-space: nowrap;
      }

      .tax-term:hover::after,
      .tax-term:focus::after {
        position: fixed;
        left: 50%;
        transform: translateX(-50%);
        bottom: 1rem;
        width: min(320px, calc(100vw - 2rem));
        max-width: calc(100vw - 2rem);
      }
    }

    @media (prefers-reduced-motion: reduce) {
      *, *::before, *::after {
        animation-duration: 0.01ms !important;
        animation-iteration-count: 1 !important;
        transition-duration: 0.01ms !important;
        scroll-behavior: auto !important;
      }
    }

    @media print {
      body {
        background: #fff !important;
        color: #111 !important;
        padding: 0;
      }

      .header-utilities,
      .reader-prefs-bar,
      .how-it-works-panel,
      .telemetry-panel,
      .search-console,
      .orbital-sidebar,
      .mobile-inline-conversion,
      .archive-lazy-cta,
      .share-btn,
      .view-switcher,
      .pagination-bar,
      .skip-link,
      .modal-backdrop {
        display: none !important;
      }

      .workspace-grid {
        display: block;
      }

      .station-header,
      .intercept-card,
      .directorate-feature {
        background: #fff;
        color: #111;
        border: 1px solid #999;
        box-shadow: none;
        break-inside: avoid;
      }

      .station-title,
      .card-title,
      .card-title a,
      .intercept-para,
      .sig-outlet {
        color: #111 !important;
      }

      .inference-para {
        background: #f5f5f5;
        border-left-color: #333;
      }

      .inference-tag,
      .log-id {
        color: #111;
        background: #eee;
        border-color: #999;
      }
    }
  </style>
</head>
<body class="font-sans no-scanlines">
  <a class="skip-link" href="#latest-24h-section">Skip to latest news</a>
  <main class="terminal-shell">
    <header class="station-header hud-frame">
      <div class="status-bar">
        <span class="status-indicator"><span class="pulse-dot"></span>ORBITAL UPLINK // SOL-3 ORBIT</span>
        <div class="header-utilities">
          <a href="/directorate" class="util-btn">Directorate ({{DIRECTORATE_COUNT}})</a>
          <button type="button" id="toggle-how-btn" class="util-btn" aria-expanded="false">How It Works</button>
          <button type="button" id="toggle-telemetry-btn" class="util-btn">Telemetry</button>
          <button type="button" id="toggle-reader-prefs-btn" class="util-btn">Reader Mode</button>
          <button type="button" id="open-glossary-btn" class="util-btn">Protocol Guide</button>
          <a href="/rss" class="util-btn">RSS</a>
          <span class="unit-callsign">UNIT 11-GAMMA</span>
        </div>
        <div class="mobile-top-controls">
          <a href="/directorate" class="util-btn">Directorate</a>
          <button type="button" id="mobile-menu-btn" class="mobile-menu-btn" aria-expanded="false" aria-controls="mobile-nav-drawer">&#9776; Menu</button>
        </div>
      </div>
      <div class="station-brand-row">
        <svg class="station-logo" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="42" height="42" role="img" aria-label="Directive 88-Alpha emblem">
          <rect width="64" height="64" rx="12" fill="#070b0a"/>
          <path d="M 10 32 A 22 22 0 0 1 32 10" fill="none" stroke="#45e6a8" stroke-width="1" opacity="0.78"/>
          <path d="M 54 32 A 22 22 0 0 1 32 54" fill="none" stroke="#45e6a8" stroke-width="1" opacity="0.78"/>
          <circle cx="32" cy="32" r="20" fill="none" stroke="#45e6a8" stroke-width="2.4"/>
          <circle cx="32" cy="32" r="4.2" fill="none" stroke="#45e6a8" stroke-width="1.2"/>
          <circle cx="32" cy="32" r="1.6" fill="#45e6a8"/>
          <ellipse cx="32" cy="32" rx="30" ry="10.5" fill="none" stroke="#5fd7e6" stroke-width="2.2" transform="rotate(-42 32 32)"/>
          <circle cx="53.5" cy="12.5" r="4.4" fill="#f2c14e"/>
        </svg>
        <h1 class="station-title">DIRECTIVE 88-ALPHA</h1>
      </div>
      <nav id="mobile-nav-drawer" class="mobile-nav-drawer" aria-label="Mobile Navigation Menu">
        <div class="mobile-nav-section-label">Navigate &amp; Tools</div>
        <div class="mobile-nav-grid">
          <a href="/directorate" class="mobile-nav-btn primary">Directorate ({{DIRECTORATE_COUNT}})</a>
          <button type="button" class="mobile-nav-btn accent" data-mobile-action="subscribe">Email Briefings</button>
          <button type="button" class="mobile-nav-btn" data-mobile-action="search">Search Archive</button>
          <button type="button" class="mobile-nav-btn" data-mobile-action="how">How It Works</button>
          <button type="button" class="mobile-nav-btn" data-mobile-action="reader">Reader Mode</button>
          <button type="button" class="mobile-nav-btn" data-mobile-action="telemetry">Telemetry Chart</button>
          <button type="button" class="mobile-nav-btn" data-mobile-action="glossary">Protocol Guide</button>
          <a href="/rss" class="mobile-nav-btn">RSS 2.0 Feed</a>
        </div>
        <div class="mobile-nav-section-label">Quick Orbital Jumps</div>
        <div class="mobile-nav-jumps">
          <a href="{{LATEST_DAILY_HREF}}" class="jump-item">
            <span class="jump-label"><span>Latest Daily Planetary Digest</span><span class="jump-tag">22:00 UTC &rarr;</span></span>
          </a>
          <button type="button" class="jump-item" data-mobile-action="internal-logs">
            <span class="jump-label"><span>Weekly Observer Internal Logs</span><span class="jump-tag">{{INTERNAL_LOG_COUNT}} Logs</span></span>
          </button>
          <button type="button" class="jump-item" data-mobile-action="daily-view">
            <span class="jump-label"><span>Daily Briefing Archive Mode</span><span class="jump-tag">By Day</span></span>
          </button>
          <button type="button" class="jump-item" data-mobile-action="random">
            <span class="jump-label"><span>Orbital Recall</span><span class="jump-tag">Random</span></span>
          </button>
          <button type="button" class="jump-item" data-mobile-action="covid">
            <span class="jump-label"><span>Origin Point · Dec 2019</span><span class="jump-tag">Epoch 00</span></span>
          </button>
        </div>
      </nav>
      <p class="station-subtitle">Real global news distilled every 2 hours from 29 international newsrooms into verified facts and detached <span class="inference-tag">[Inference]</span>. Ad-free, zero-tracker, and archived unbroken from December 2019 to present by Observer Unit 11-Gamma.</p>
      <div class="telemetry-strip">
        <span>Last 24h: <strong id="telemetry-24h-count">{{LAST_24H_COUNT}} records</strong></span>
        <span title="{{CURRENT_EPOCH}}">Epoch: <strong>{{CURRENT_EPOCH_SHORT}}</strong></span>
        <span>Archive: <strong id="telemetry-record-counts">{{TOTAL_RECORDS}} records</strong></span>
        <span>Sync: <strong>{{LAST_SYNC}}</strong></span>
        <span title="Countdown to next scheduled 2-hour RSS harvest (:15 UTC)">Next Sweep: <strong id="next-sweep-countdown">--h --m</strong></span>
        <span class="telemetry-secondary">Quarter: <strong>{{CURRENT_QUARTER}}</strong></span>
        <span class="telemetry-secondary">Span: <strong>{{ARCHIVE_SPAN}}</strong></span>
        <span class="telemetry-secondary" title="Simulated Unit 11-Gamma LEO sub-satellite position (422 km, 51.6° inc)">Sub-Point: <strong id="orbital-subpoint">--° --°</strong></span>
      </div>
      <section id="how-it-works-panel" class="how-it-works-panel" aria-label="How Directive 88-Alpha Works">
        <div class="how-it-works-grid">
          <div class="hiw-card">
            <div class="hiw-title">1. 29 Global Feeds</div>
            <div class="hiw-body">Harvests 29 verified English newsrooms across Europe, Americas, Asia-Pacific, Middle East, Africa, markets, and science every 2 hours with tracking parameters stripped.</div>
          </div>
          <div class="hiw-card">
            <div class="hiw-title">2. Facts vs. [Inference]</div>
            <div class="hiw-body">Paragraph 1 logs corroborated empirical events only. Paragraph 2 separates detached structural <span class="inference-tag">[Inference]</span> in plain Australian English.</div>
          </div>
          <div class="hiw-card">
            <div class="hiw-title">3. Novelty Gate &amp; Audit</div>
            <div class="hiw-body">One major global story per cycle; quiet windows trigger a <code>SKIP</code> gate instead of filler. Every record is checked by our open-source strict audit suite.</div>
          </div>
          <div class="hiw-card">
            <div class="hiw-title">4. Open Source &amp; Corrections</div>
            <div class="hiw-body">Inspect the <a href="https://github.com/directive88/directive-88-alpha-v3/blob/main/observer_protocol.md" target="_blank" rel="noopener noreferrer">exact system prompt</a> and <a href="https://github.com/directive88/directive-88-alpha-v3" target="_blank" rel="noopener noreferrer">source code</a>, or <a href="https://github.com/directive88/directive-88-alpha-v3/issues/new?title=Factual+Correction+Report&amp;body=Entry+ID%3A+%0AIssue+observed%3A+%0ASource+link%3A+" target="_blank" rel="noopener noreferrer">report a factual error</a>.</div>
          </div>
        </div>
      </section>
      <div id="reader-prefs-bar" class="reader-prefs-bar" aria-label="Reader Preferences">
        <span class="pref-group">
          <span>Theme:</span>
          <button type="button" class="pref-btn" data-pref-theme="phosphor">Phosphor</button>
          <button type="button" class="pref-btn" data-pref-theme="amber">Amber</button>
          <button type="button" class="pref-btn" data-pref-theme="slate">Slate</button>
          <button type="button" class="pref-btn" data-pref-theme="violet">Violet</button>
          <button type="button" class="pref-btn" data-pref-theme="dark">Dark</button>
          <button type="button" class="pref-btn" data-pref-theme="manual">Light</button>
        </span>
        <span class="pref-group">
          <span>Text Size:</span>
          <button type="button" class="pref-btn" data-pref-size="normal">Normal</button>
          <button type="button" class="pref-btn" data-pref-size="large">Large</button>
        </span>
        <span class="pref-group">
          <span>Typeface:</span>
          <button type="button" class="pref-btn" data-pref-font="sans">Clean Sans</button>
          <button type="button" class="pref-btn" data-pref-font="mono">Terminal Mono</button>
        </span>
        <span class="pref-group">
          <span>Scanlines:</span>
          <button type="button" class="pref-btn" data-pref-scan="off">Off</button>
          <button type="button" class="pref-btn" data-pref-scan="on">On</button>
        </span>
      </div>
    </header>

    <section id="telemetry-panel" class="telemetry-panel" aria-label="Planetary Telemetry Topic Shift">
      <div class="telemetry-panel-header">
        <span class="telemetry-panel-title">Planetary Telemetry // Global Topic Shift Across Epochs (2020–{{MAX_YEAR}})</span>
        <button type="button" id="close-telemetry-btn" class="internal-log-toggle">Close</button>
      </div>
      <div id="telemetry-legend" class="telemetry-legend"></div>
      <div id="telemetry-chart" class="telemetry-chart"></div>
    </section>

    <div class="workspace-grid">
      <div class="main-column">
        <section id="latest-24h-section" class="latest-section" aria-label="Latest Global News (Last 24 Hours)">
          <div class="latest-section-bar">
            <div class="latest-bar-left">
              <span class="latest-section-kicker"><span class="pulse-dot"></span>Latest · Last 24 Hours</span>
              <span id="latest-24h-pill" class="live-24h-pill">{{LAST_24H_LABEL}}</span>
            </div>
            <div class="latest-bar-actions">
              <a href="{{LATEST_DAILY_HREF}}" class="util-btn">Latest Daily Digest</a>
              <button type="button" id="jump-search-btn" class="util-btn">Search Archive (/)</button>
            </div>
          </div>
          <div id="latest-24h-feed" class="intercept-feed">
{{FALLBACK_CARDS}}
          </div>
        </section>

        <section id="mobile-inline-conversion" class="mobile-inline-conversion" aria-label="Mobile Email Briefing Signup">
          <div class="subscribe-panel">
            <div class="subscribe-header">
              <span class="subscribe-kicker">Email Briefings</span>
              <span class="subscribe-note">Free · Zero Trackers</span>
            </div>
            <p class="subscribe-desc">Get verified global news and detached <strong>[Inference]</strong> in your inbox. Pick a daily roundup, a Sunday weekly synthesis, or both.</p>
            <div class="cadence-group" role="radiogroup" aria-label="Email briefing cadence (mobile)">
              <button type="button" class="cadence-btn active" data-cadence="weekly" role="radio" aria-checked="true">Weekly<small>Sun 18:00 UTC</small></button>
              <button type="button" class="cadence-btn" data-cadence="daily" role="radio" aria-checked="false">Daily<small>22:00 UTC</small></button>
              <button type="button" class="cadence-btn" data-cadence="both" role="radio" aria-checked="false">Both<small>Daily + Weekly</small></button>
            </div>
            <form class="subscribe-form js-subscribe-form" data-sub-source="index-mobile" novalidate style="flex-direction:column;">
              <input type="text" name="website" class="subscribe-hp" tabindex="-1" autocomplete="off" aria-hidden="true">
              <input type="hidden" name="cadence" value="weekly">
              <input
                type="email"
                name="email"
                class="subscribe-input"
                placeholder="you@domain.com"
                required
                autocomplete="email"
                aria-label="Email address for Directive 88-Alpha briefings"
              >
              <div class="turnstile-slot" style="width:100%;"></div>
              <button type="submit" class="subscribe-submit">Subscribe Free</button>
            </form>
            <div class="subscribe-status" aria-live="polite"></div>
            <div class="subscribe-previews">
              <span>Preview: <a href="{{LATEST_WEEKLY_HREF}}">Latest Weekly</a> · <a href="{{LATEST_DAILY_HREF}}">Latest Daily</a></span>
              <span>1-click unsubscribe</span>
            </div>
          </div>
        </section>

        {{FEATURED_DIRECTORATE_HTML}}

        <section id="archive-explorer" aria-label="Full Historical Archive Search">
          <div class="archive-section-head">
            <span class="archive-section-title">Full Global Archive · 2019–{{MAX_YEAR}}</span>
            <span class="archive-section-sub">{{TOTAL_RECORDS}} indexed dossiers · Instant search loads full history on demand</span>
          </div>

          <section class="search-console" aria-label="Archive Search Console" style="padding:1rem 1.15rem;margin-bottom:1rem;">
            <div class="search-input-row" style="margin-bottom:0.75rem;">
              <div class="search-input-wrap">
                <span class="search-prompt" aria-hidden="true">&gt;</span>
                <input
                  type="search"
                  id="archive-search"
                  class="search-input"
                  placeholder='Search 2019–{{MAX_YEAR}} archive (/): Gaza, Nvidia, Artemis II, 88.I.11.3'
                  autocomplete="off"
                  aria-label="Search full Directive 88-Alpha archive"
                >
                <button type="button" id="clear-query-btn" class="clear-query-btn" title="Clear search (Esc)" aria-label="Clear search">✕</button>
              </div>
              <button type="button" id="toggle-filters-btn" class="filters-toggle-btn" aria-expanded="false">Filters</button>
            </div>

            <div id="epoch-pills" class="epoch-pills" role="group" aria-label="Filter by Epoch" style="margin-bottom:0;"></div>

            <div id="advanced-filters-drawer" class="advanced-filters-drawer">
              <div class="controls-grid">
                <div class="control-field">
                  <label for="topic-filter">News Topic</label>
                  <select id="topic-filter" class="control-select">
                    <option value="ALL">All Global Topics</option>
                  </select>
                </div>
                <div class="control-field">
                  <label for="kind-filter">Record Type</label>
                  <select id="kind-filter" class="control-select">
                    <option value="ALL">All Record Types</option>
                    <option value="last24h">Last 24 Hours (Rolling)</option>
                    <option value="live">Live Field Intercepts (Today UTC)</option>
                    <option value="daily_digest">Daily Planetary Digests</option>
                    <option value="historical">Archived Intercepts (2020–{{MAX_YEAR}})</option>
                    <option value="internal_log">Observer Internal Logs</option>
                    <option value="protocol">Founding Protocol (2019)</option>
                  </select>
                </div>
                <div class="control-field">
                  <label for="date-from">From Date</label>
                  <input type="date" id="date-from" class="control-date" min="{{MIN_DATE}}" max="{{MAX_DATE}}">
                </div>
                <div class="control-field">
                  <label for="date-to">To Date</label>
                  <input type="date" id="date-to" class="control-date" min="{{MIN_DATE}}" max="{{MAX_DATE}}">
                </div>
                <div class="control-field">
                  <label for="sort-order">Timeline Order</label>
                  <select id="sort-order" class="control-select">
                    <option value="desc">Newest ({{MAX_YEAR}} → 2019)</option>
                    <option value="asc">Oldest (2019 → {{MAX_YEAR}})</option>
                  </select>
                </div>
              </div>

              <div class="filter-actions-row">
                <button type="button" id="reset-filters-btn" class="reset-btn">Reset All Filters</button>
              </div>
            </div>
          </section>

          <div id="focus-banner" class="focus-banner" aria-live="polite">
            <span id="focus-banner-text">Focused Record View</span>
            <button type="button" id="exit-focus-btn" class="util-btn">Return to Full Archive</button>
          </div>

          <div id="epoch-banner" class="epoch-banner" aria-live="polite">
            <div id="epoch-banner-title" class="epoch-banner-title"></div>
            <div id="epoch-banner-subject" class="epoch-banner-subject"></div>
          </div>

          <div id="archive-lazy-cta" class="archive-lazy-cta">
            <div class="archive-lazy-copy">
              <strong>Explore All {{TOTAL_RECORDS}} Historical Dossiers ({{ARCHIVE_SPAN}})</strong>
              <span>Type a search query, tap an Epoch pill above, or load the complete archive timeline on demand.</span>
            </div>
            <button type="button" id="explore-archive-btn" class="explore-archive-btn">Load Full Archive ({{TOTAL_RECORDS}})</button>
          </div>

          <div id="archive-feed-header" class="feed-section-header" style="display:none;">
            <span id="results-summary" class="results-count">Archive ready</span>
            <div class="view-switcher" role="group" aria-label="Display Mode">
              <button type="button" id="view-stream-btn" class="view-btn active">Stream View</button>
              <button type="button" id="view-daily-btn" class="view-btn">Daily Briefing</button>
            </div>
          </div>

          <section id="archive-results" class="intercept-feed" aria-label="Archive Records"></section>

          <div id="pagination-bar" class="pagination-bar"></div>
        </section>
      </div>

      <aside class="orbital-sidebar" aria-label="Orbital Tools and Subscriptions">
        <section id="subscribe-panel" class="subscribe-panel" aria-label="Email Briefings Signup">
          <div class="subscribe-header">
            <span class="subscribe-kicker">Email Briefings</span>
            <span class="subscribe-note">Free · Zero Trackers</span>
          </div>
          <p class="subscribe-desc">Get verified global news and detached <strong>[Inference]</strong> in your inbox. Pick a daily roundup, a Sunday weekly synthesis, or both.</p>
          <div class="cadence-group" role="radiogroup" aria-label="Email briefing cadence">
            <button type="button" class="cadence-btn active" data-cadence="weekly" role="radio" aria-checked="true">Weekly<small>Sun 18:00 UTC</small></button>
            <button type="button" class="cadence-btn" data-cadence="daily" role="radio" aria-checked="false">Daily<small>22:00 UTC</small></button>
            <button type="button" class="cadence-btn" data-cadence="both" role="radio" aria-checked="false">Both<small>Daily + Weekly</small></button>
          </div>
          <form id="subscribe-form" class="subscribe-form js-subscribe-form" data-sub-source="index" novalidate style="flex-direction:column;">
            <input type="text" name="website" id="subscribe-hp" class="subscribe-hp" tabindex="-1" autocomplete="off" aria-hidden="true">
            <input type="hidden" name="cadence" value="weekly">
            <input
              type="email"
              name="email"
              id="subscribe-email"
              class="subscribe-input"
              placeholder="you@domain.com"
              required
              autocomplete="email"
              aria-label="Email address for Directive 88-Alpha briefings"
            >
            <div class="turnstile-slot" style="width:100%;"></div>
            <button type="submit" id="subscribe-submit" class="subscribe-submit">Subscribe Free</button>
          </form>
          <div id="subscribe-status" class="subscribe-status" aria-live="polite"></div>
          <div class="subscribe-previews">
            <span>Preview: <a href="{{LATEST_WEEKLY_HREF}}">Latest Weekly</a> · <a href="{{LATEST_DAILY_HREF}}">Latest Daily</a></span>
            <span>1-click unsubscribe</span>
          </div>
        </section>

        <section id="sidebar-quick-jumps" class="sidebar-card" aria-label="Quick Orbital Jumps">
          <div class="sidebar-card-title">Quick Orbital Jumps</div>
          <div class="jump-list">
            <a href="/directorate" class="jump-item jump-highlight">
              <span class="jump-label"><span>Directorate Briefings</span><span class="jump-tag">{{DIRECTORATE_COUNT}} Dossiers &rarr;</span></span>
              <span class="jump-desc">Long-form species-level syntheses and Semantic Drift audits.</span>
            </a>
            <a href="{{LATEST_DAILY_HREF}}" class="jump-item">
              <span class="jump-label"><span>Latest Daily Planetary Digest</span><span class="jump-tag">22:00 UTC &rarr;</span></span>
              <span class="jump-desc">End-of-day synthesis of the cycle's top global shifts.</span>
            </a>
            <button type="button" id="filter-internal-logs-btn" class="jump-item">
              <span class="jump-label"><span>Weekly Observer Internal Logs</span><span class="jump-tag">{{INTERNAL_LOG_COUNT}} Logs</span></span>
              <span class="jump-desc">Sunday meta-reviews tracking structural planetary trajectories.</span>
            </button>
            <button type="button" id="today-briefing-btn" class="jump-item">
              <span class="jump-label"><span>Daily Briefing Archive Mode</span><span class="jump-tag">By Day</span></span>
              <span class="jump-desc">Group historical intercepts day-by-day for fast scanning.</span>
            </button>
            <button type="button" id="random-entry-btn" class="jump-item">
              <span class="jump-label"><span>Orbital Recall</span><span class="jump-tag">Random</span></span>
              <span class="jump-desc">Pull a random corroborated dossier from 2019–{{MAX_YEAR}}.</span>
            </button>
            <button type="button" id="jump-covid-btn" class="jump-item">
              <span class="jump-label"><span>Origin Point · Dec 2019</span><span class="jump-tag">Epoch 00</span></span>
              <span class="jump-desc">Return to the first Wuhan intercepts and Founding Protocol.</span>
            </button>
          </div>
        </section>

        <section id="orbital-track-panel" class="orbit-card hud-frame" aria-label="Unit 11-Gamma Orbital Ground Track">
          <div class="orbit-header">
            <span>SOL-3 ORBITAL TRACK</span>
            <span class="orbit-header-right">
              <span id="orbit-num-badge" class="orbit-num">ORB #--</span>
              <span id="orbit-phase-badge" class="orbit-phase-badge">SUNLIT</span>
            </span>
          </div>
          <div id="orbit-svg-wrap" class="orbit-svg-wrap">
            <svg id="orbit-svg" class="orbit-svg" viewBox="0 0 360 180" role="img" aria-label="Real-time solar terminator and simulated orbital ground track of Observer Unit 11-Gamma above Sol-3">
              <defs>
                <clipPath id="sol3-clip"><rect x="0" y="0" width="360" height="180"/></clipPath>
                <filter id="orb-glow" x="-30%" y="-30%" width="160%" height="160%">
                  <feGaussianBlur stdDeviation="1.35" result="blur"/>
                  <feMerge>
                    <feMergeNode in="blur"/>
                    <feMergeNode in="SourceGraphic"/>
                  </feMerge>
                </filter>
              </defs>
              <g clip-path="url(#sol3-clip)">
                <!-- Degree graticule (30 deg steps) -->
                <g class="orbit-grid">
                  <line x1="30" y1="0" x2="30" y2="180"/>
                  <line x1="60" y1="0" x2="60" y2="180"/>
                  <line x1="90" y1="0" x2="90" y2="180"/>
                  <line x1="120" y1="0" x2="120" y2="180"/>
                  <line x1="150" y1="0" x2="150" y2="180"/>
                  <line x1="180" y1="0" x2="180" y2="180"/>
                  <line x1="210" y1="0" x2="210" y2="180"/>
                  <line x1="240" y1="0" x2="240" y2="180"/>
                  <line x1="270" y1="0" x2="270" y2="180"/>
                  <line x1="300" y1="0" x2="300" y2="180"/>
                  <line x1="330" y1="0" x2="330" y2="180"/>
                  <line x1="0" y1="30" x2="360" y2="30"/>
                  <line x1="0" y1="60" x2="360" y2="60"/>
                  <line x1="0" y1="120" x2="360" y2="120"/>
                  <line x1="0" y1="150" x2="360" y2="150"/>
                  <line class="orbit-tropic" x1="0" y1="66.5" x2="360" y2="66.5"/>
                  <line class="orbit-tropic" x1="0" y1="113.5" x2="360" y2="113.5"/>
                  <line class="orbit-equator" x1="0" y1="90" x2="360" y2="90"/>
                </g>
                <!-- Public-domain Natural Earth 110m simplified Sol-3 coastlines -->
                <path class="orbit-land" d="M120.4,170L120.1,170.5L119.8,171L113.7,170.3L119.4,169.6ZM20.8,169.5L16.3,168.6L20.5,169ZM134.8,168L136.7,170L125.8,170.6L133.3,167.8ZM81,161.9L83.8,162.5L77.7,161.9L79.6,161.9ZM111.5,161L111.2,162.2L105,162.1L107.9,161.2L108.8,159L111.3,160.5ZM121.4,154.2L118,154.8L117.9,156.2L114.3,158L118.2,160.7L119.2,163.7L109.4,166.6L102.8,166.7L106.3,167.9L102.1,168.4L102,168.8L102,169.2L121.8,173.2L151.5,170.3L150.3,169.3L144.4,169.5L144.1,169.1L144.2,168.3L162.5,165.1L163.4,164.8L164.3,164.5L164.6,164.1L163.5,163.9L163.9,163.5L164.6,163.1L173.1,160.9L179.8,161.6L187.7,159.9L190.8,160.8L197,159.9L207.1,160.5L213.9,158.5L218.6,159.8L234.5,155.8L241.4,158L248.9,157.9L249.6,159.7L248.6,159.9L247.8,160.3L247.9,160.7L249.1,160.7L247.9,161.9L248.7,162.2L249.9,162.3L253.9,159.9L268,156.2L269.7,157.2L275.8,157.4L279.7,157.2L282.8,155.6L287.2,157L293.6,155.9L299.8,157.3L314.8,156.2L315,155.7L315.1,155.3L317.5,157L325.5,156.9L328.8,158.4L351.2,161.7L349.3,163.7L343.6,166.2L344.7,168.2L346.6,168.3L347,168.8L341.8,169.2L339.8,170.9L349.4,173.8L360,174.7L360,180L0,180L0,174.7L0.1,174.7L0.9,174.1L10,173.9L21.9,175.4L36.9,175L26.4,173.7L27.1,172L23.2,171.1L33.6,170.3L24.7,169.1L21.9,168L21.6,166.9L28.7,167.4L33.9,166.5L33.8,165.4L44.8,164.3L66.1,163.7L72.4,165.2L79.9,164.9L76.3,162.6L82.3,163.6L90.8,162.6L105.1,163.9L112.6,162.5L111.5,159.7L112.7,156.9L117,154.6L122.4,153.9ZM112.2,143.8L113.5,144.4L115,144.7L110.8,145.5L105.3,142.8L108.9,144.1L110.7,142.5L111.8,143.1ZM121.5,141.1L122.2,141.6L122,141.9L118.8,141.8L120,141.2L120.8,141.5ZM325.4,130.8L328.3,130.9L327.9,133.2L326,133.5L324.7,130.7ZM353,130.9L354.2,131.3L353.1,133.9L352.3,133.9L351.5,134.2L349.3,136.6L346.7,136.2L352.8,130.5ZM354.6,126.2L356,127.6L358.5,127.7L355.2,131.7L354.9,129.9L353.8,129.5L354.7,127.4L352.6,124.5L354.3,125.3ZM230.1,103.6L230.4,105.7L227.1,114.9L224,115L223.3,112.1L224.4,110.1L224.4,106.2L227.7,104.6L229.2,102L229.5,102.5L229.8,102.9ZM323.6,103.8L325.4,105L326.4,109L332.9,115.3L333.1,120.9L330,127.4L326.3,129L325,127.9L324.5,128.1L323.6,128.8L320.6,128L318.1,125.6L318.4,125.1L318.2,124.4L317.7,125.1L316.8,125.3L317.8,122.9L316,124.9L314.3,122.6L311.3,121.5L306.1,122.2L303.7,123.9L299.9,124L298,125.1L295,124.2L295.7,121.6L293.3,116.1L294.2,116.3L293.4,114.4L294.1,111.8L294.2,112.5L296.7,110.7L300.9,109.7L305.7,104.2L309.6,105L310.6,102.5L312.6,102.1L312.4,101.1L316.5,101.9L315.5,105L320.2,107.7L322.5,100.7L323.6,103.4ZM304.4,100.1L303.6,100.4L303.5,100.2L307.3,98.4L305.1,99.4ZM288.6,96.8L292.6,96.9L295.7,98.4L285.4,96.9L286.1,95.9L288.5,96.4ZM332,95.5L330.2,96.3L328.3,95.7L330.8,95.5L331.5,94.2L332.3,94.9ZM314.1,91.2L314.4,92.8L315.5,93.4L318.3,91.7L324.6,93.9L327.6,96.1L327.2,97.4L330.7,100.6L327.9,100.1L324.7,97.6L322.6,99.3L317.6,98.4L318,97.6L318.7,97.3L318.4,96.2L317.9,95.4L313.7,93.5L313.4,94L313,94.1L312,92.8L313.7,92.2L310.5,90.9L314,90.8ZM305.2,88.6L304.4,89.6L303.7,89.8L300.2,89.8L300,90.5L300.9,91.4L301.5,91L303.3,90.6L301.5,91.9L303.2,95.3L301.7,94.9L301,92.6L300.4,95.5L299.8,95.7L299.4,95.4L298.8,92.8L300,89.4L305.1,88.4ZM308.7,88.9L308.1,90.9L307.7,90.3L307.4,89L307.6,88.2L307.9,87.8L308,88.4L308.6,88.5ZM285.8,95.9L282.6,94.2L275.3,84.5L275.9,84.6L277.5,84.8L282.5,88.6L286.1,93.1L285.9,94.3ZM297.9,88.2L299,89.1L297.8,89.2L296.1,94L290.2,92.9L289.1,90.5L289.7,88L293,86.9L296.7,83.1L299.2,84.6L297.3,86.8L298,87.7ZM306.4,81.6L305.4,84.4L303.6,82.2L301.9,82.8L305.5,81L305.4,80.2L306.2,80.7L306.3,81.2ZM261.2,83.8L260.3,84L259.9,83.2L259.7,81.8L260.1,80.2L261.6,83.5ZM301.3,71.5L301.9,71.8L302.2,71.5L302.5,72.9L301.7,75.7L304,76.2L304.1,77.5L300.6,76.1L299.9,73.6L300.7,71.5ZM107.4,70.1L111.7,71.4L108.6,72.4L105.5,71.7L107.7,71.3L106.8,70.1ZM290.3,71.3L289.5,71.8L288.7,71.5L288.6,70.6L290.8,69.9L291,70.3L290.6,70.7ZM100.3,67.2L105.8,69.7L102.2,70.1L102.9,69.6L101.3,68.4L98.2,67.4L95,68.1L99.4,66.9ZM301.2,67.2L300.7,68L300.2,67.2L300.1,66.4L300.7,65.5L301.5,64.7L302,65L301.8,65.6ZM195.5,51.8L195.1,53.4L192.4,52.4L194.8,51.9ZM189.2,48.8L189.8,49.5L189.7,50.8L189.2,50.8L188.8,51.1L188.7,49.1ZM321,52.9L320.3,54.9L315.8,56.5L315.1,56.2L315.1,55.4L311,56.1L312,56.9L311.3,58.5L310.7,59L310.2,58.6L309.4,56.7L312.6,54.6L314.6,54.3L315.7,54.5L316.7,52.7L317.4,53.2L318.9,52.2L319.4,51.8L320.1,50.6L319.9,49.4L320.3,48.8L321.4,48.6L321.9,50L321.9,50.8L321,51.8ZM323.9,45.8L324.6,46L325.3,45.6L325.5,46.7L320,48.4L322,44.4L323.1,45.5ZM56.5,41.5L51.6,39.2L56.1,40.9ZM123.9,39.3L123.2,40.2L126.9,41.3L126.9,43.3L126.5,43.4L125.8,43.2L126,42.4L125.8,42.2L124.6,43.1L120.7,42.4L122.6,39.3L124.4,38.7ZM323.6,39.3L324.7,41L323.2,40.7L322.6,42.1L323.5,43.2L323.5,43.9L322.7,43.3L322.1,44L321.7,36.7L322.7,35.6L323.2,38.2ZM173.2,37.7L171.4,38.3L170,38.2L170.8,37.1L170.3,36.1L173.3,34.8L174.3,35.4L173.8,36.1L174,36.8ZM177,31.4L175.9,32.4L176.9,32.3L178,32.3L177.8,33.1L176.9,34L181.7,37.3L181.4,38.7L174.8,40L176.6,38.6L175,38.4L174.7,38L175.8,37.7L175.2,37.2L175.4,36.5L176.9,36.6L177.1,36L175,34.2L174.4,34.7L174.4,33.7L173.9,33.2L175.8,31.4ZM94.8,24.3L99.9,26.3L92.8,26.5L94.1,24.3ZM165.5,23.5L165.3,24.2L166.4,24.9L161.3,26.5L160,26.4L157.2,26L158.2,25.6L156,25.1L157.8,24.9L157.8,24.6L155.7,24.4L163.8,23.5ZM5,23.4L10.1,24L9.1,24.5L7.5,24.6L7.4,25.5L7,25.7L1.3,23.9L0,25L0,21L2.4,21.8L5.1,22.8ZM84.4,20.9L80.2,20.6L83.7,20.5ZM89.5,20.5L89.4,21.5L90.8,20.7L92.6,22.8L94.5,20.1L95.9,20.2L97.4,20.3L98.7,20.8L98.8,21.3L98,21.9L98.7,22.4L98.6,22.9L96.7,23.6L95.3,23.7L94.2,23.4L92.7,25.2L86.8,28L85.3,31.1L86.8,31.2L87.2,32.2L87.7,32.9L97.7,34.9L97.6,35.7L97.9,36.7L98.6,37.8L100.1,38.8L100.9,38.5L101.4,37.4L100.9,35.9L100.2,35.3L103.5,33.5L101.5,31.2L102.7,30.1L102.2,29.2L101.9,27.7L106.2,27.6L110.4,28.9L110.4,29.8L110.7,31L111.6,31.2L112.4,31.8L115.4,29.7L118.6,33L118.2,33.7L122.7,35.4L124.3,37.9L120,39.8L113.6,39.8L108.9,43.2L114.9,40.8L115.8,41.3L114.9,41.9L115.2,43L115.5,43.8L116.8,44.3L118.5,44.1L119.5,43L119.6,43.7L120.2,44.1L114.6,46.5L113.9,46.4L113.8,45.5L115.6,44.7L109.9,46.3L109.2,47.7L110,48.4L106,49.2L105.1,51.1L104.5,50.5L104.1,52.8L103.7,50.8L103,51.8L104.3,54.4L98.7,58.6L99.6,64.8L95.9,59.9L90.8,59.7L89.8,60.9L86.8,60.2L83.4,61.7L82.1,67.6L83.7,70.7L85.6,71.9L89.2,70.7L90.4,68.7L93.2,68.7L91.1,74.1L95,74L96.9,75L96.1,78.6L97.8,81L101,80.4L103.2,81.4L105.1,78.9L108.2,77.6L108.6,77.6L108.9,77.9L108.3,80.9L108.6,79L110.1,77.8L111.8,79.4L118.1,79.3L117.3,79.6L117.6,80.1L121.5,83.2L128.7,85.8L130,88.3L129.6,90.1L135.1,91.6L135.6,92.1L135.4,92.7L140,92.9L144.4,95.1L145.3,97.3L141,103.8L139.1,111.9L132.4,114.9L131.1,118.7L126.2,124.4L123.8,124.9L121.6,123.9L123.2,126.9L122.3,128.2L117.7,128.8L117.9,130.7L114.9,131.1L116.5,132.6L112.4,136.3L113.4,137L114.4,137.2L114,138.1L110.9,140.7L111.2,141.8L111.8,142.3L108.6,143.9L105.1,142.3L104.4,138.7L104.8,137.7L105.9,136.9L104.4,136.6L105.3,135.8L105.6,134.1L106.8,134.5L107.3,132.4L105.7,133.2L106.4,127.2L108.6,122.4L109.8,109.8L109.6,108.3L104,104.6L98.8,96.1L99.1,95.7L98.6,94.7L100.2,92.7L99,92.2L99.2,92L99.1,91.1L102.9,86.2L101.8,81.7L100.4,81.1L99.1,82.8L94.3,80.1L92.5,76.7L76.5,71.7L74.5,70.1L74,67.2L68.2,61.5L66.9,58.8L65.2,58.2L65.3,59.8L70.6,66.8L67.8,65.3L67.9,64.5L67.7,64L64.9,62.3L65.8,61.4L62.7,57L59.4,55.4L55.6,49.7L56.1,44.5L55.3,41.8L57.4,42.9L57.2,41L52.6,39.2L45.9,31.9L32.9,29.1L28.3,30.8L29.4,28.7L21.6,34L15.2,35.6L21.3,33L23,31.1L18,31.3L17.9,30.7L18.1,30.4L13.9,28.5L15.4,26.9L19.2,26.2L19,25.8L18.5,25.6L19.2,25.2L15,25.6L11.9,24.3L18.3,23.9L13.2,21.6L23.4,18.6L43.5,21.1L51.9,19.5L52.6,19.6L54.2,20.5L55.6,19.8L55.7,20.6L58.5,20.2L66.1,21.6L64.7,22.1L71.1,22.6L72.2,22.1L71.2,21.7L71.8,21.3L73,21.3L73.8,21.2L78.5,22.4L82.3,21.4L83.9,21.8L83.9,22.7L85.8,20.9L84.7,20.3L83.5,19.9L83.6,18.8L84.8,18.1L88.5,19.8L87.6,20.3ZM65.8,16.9L70.1,17L71,17.4L71.8,18.3L72.3,17.9L71.6,16.9L72.5,16.8L73.5,16.9L78.9,20.4L77.3,20.5L77.9,20.9L77.6,21.2L66.7,21.5L62.7,20L67.6,19.6L62.1,19.5L61.6,19.1L63.9,18.7L62.3,18.7L60.6,18.4L64.8,16.7ZM103.7,16.9L99.1,16.7L101.9,16.3ZM93.4,16.8L94.2,17.5L95.1,16.7L97.7,16.2L99.4,17.3L99.3,17.9L101.2,17.6L102.2,17.3L107.8,18.4L113,20.8L111.2,21.3L118.1,23.1L117.8,23.8L116.1,25L112,23.7L115.3,26.6L115,27.3L113.7,27.1L111.2,26.3L113.8,28.1L105.2,25.3L105.2,25.6L102.3,25.8L101.4,25.4L102.1,24.7L104,24.7L106,24.5L107.1,22.3L101,19.8L95.1,20L90.1,18.8L89.8,17.8L90.6,16.9L91.6,16.5L94.2,16.2ZM79.6,16.2L80.8,16.4L82.6,16.2L82.9,16.5L81.9,17L83.5,17.4L83.3,18.3L77.5,17.5L77.5,17.2L79.6,17.3L78.5,16.6ZM86.8,17.2L85.7,18L84.6,17.9L84,17.1L84,16.6L89.5,16.1L88,17ZM59.5,18.6L56.9,19.1L56.4,18.7L54.1,18.1L56.1,16.3L55.1,15.7L64.5,16.5L59.5,18.2ZM86.4,15L83.2,15.1L86,14.7ZM325.1,14.4L319,15.4L317,14.7L321.5,13.9ZM81.5,13.3L82.3,13.7L82.3,14.3L81.8,15L77.5,14.4L77.4,13.7L81.4,13.4ZM71.8,13.8L74.3,14.5L67.8,15.6L66.3,15.6L66.1,15.3L68.2,14.8L63.7,15L62.3,14.8L63.7,13.8L64.6,13.5L70.9,14.5L69.5,13.6L70.4,13.2L71.5,13.3ZM237.5,19.3L236.9,19.4L233.7,19.2L231.5,18L235.6,14.9L248.9,13.5L238.5,15.7L237,16.7L235.4,17.6L235.6,18.5ZM85.3,12.9L90.8,14.4L98.9,14.3L99.9,14.7L100.2,15.1L87.6,15.2L87.2,14.6L87.1,14.1L83.3,12.8ZM63.8,12.4L63.7,13.1L62.9,13.5L57.1,13.9L62.4,12.5ZM287,13L294.1,14.2L289.4,15.8L299,16.9L307,16.4L311.3,19.2L312.3,18.2L319.9,18.5L319.1,17.6L320.5,17.2L329.5,17.8L330.4,18.4L333,19.2L337,19L339,19.1L340.9,20.6L347.8,20.4L349.6,21.3L350.8,21L350,20.3L350.5,19.9L353.6,20.2L355.7,20.1L358.6,20.6L360,21L360,25L357.4,25.4L359.2,27.7L353.7,28.3L350.3,30.1L348.9,29.4L343.5,30.1L343.2,30.8L342,31.8L342.1,32.2L343.2,32.4L343.1,33.8L336.8,39L335.4,34.6L335.9,33.2L343.7,28.9L344.5,27.4L340.1,29.5L339.3,28.2L336.7,28.6L334.2,30.2L335,30.9L322.2,31L319,32.9L315.1,35.3L319.9,35.8L321.3,36.9L321.4,37.8L320.1,41.6L316.9,44.9L313.5,47.2L310.9,47.4L307.5,50.2L309.5,53.2L309.5,54.4L309.1,54.9L306.5,55.6L306.1,53.3L306.9,53.1L304.7,51.9L305.3,50.4L301.1,51.1L302.2,49.6L301.6,49.1L298,50.8L298.9,52.6L302.4,52.5L299.2,55.1L301.9,58.3L301.7,61.8L295.9,67.2L290.8,68.6L290.4,69.7L289.9,68.6L288.5,68.3L288.1,68.4L286.7,69.3L285.9,70.2L288.9,74.7L289.3,76.6L289.2,78.3L285.2,81.4L284.8,80.8L285.1,80.1L280.1,76.6L279.2,80.8L283.4,85.1L284.2,88.7L281.4,87.2L280.1,83.5L278.3,82.2L278.8,78.6L277.2,73.1L274.2,74L273.7,70.3L271.4,67.2L267,68.5L262.2,73.4L260.3,74.1L259.9,79.6L257.5,82L253.5,74L252.6,68.6L251.2,69.2L250.5,69.1L246.4,64.6L237.4,64.3L237,63L233.5,63.2L230.1,59.9L228,60L230.8,65.2L231.6,64.2L231.8,66L234,65.9L236.4,63.6L236.8,65.8L239.8,67.7L235.3,72.8L223.5,77.4L222.3,72.5L214.6,61.9L215,60.6L213.9,62.4L212.4,60.1L216.9,68L217.5,71.4L223.1,77.3L222.7,78.3L224.6,79.6L231.1,78L231,79.4L228.6,84.7L219.2,94.7L218.7,95.9L220.8,104.7L219.5,106.7L214.8,109.8L215.5,114.1L212.6,115.7L212.2,118.8L205.8,123.9L200.1,124.8L198.4,124.1L198.2,121.7L195.2,117.1L194.3,112.1L191.8,108.1L193.7,100.7L191.9,95L188.8,91.1L189.8,86.9L188.5,85.2L185.9,85.7L184.3,83.7L178,85.3L171,85.2L163.3,77.6L162.4,75.3L163.9,71.9L163,68.1L165.6,63.7L170.4,60.1L170.7,57.4L174.1,54.2L177.8,54.8L181.5,53.4L189.5,52.6L191.1,53.1L190.3,56.2L199.1,59.7L201.5,57.2L208.9,59.1L213.8,59L216.2,53.3L209.7,53.9L208.7,53.3L207.6,53.3L206.2,50.5L213.5,48L218.3,49.1L221.7,48L216.7,44.8L219.1,42.7L215,43.7L216.3,44.9L215.2,45.1L213.9,45.6L212.5,44.7L212.6,44.5L213.6,44.1L210.7,43.4L207.7,47.4L208.8,48.9L202.6,49.7L204,52.3L203.1,52.1L202.5,53.6L199.4,49.7L199.4,48.1L193.1,44.3L192.6,45.9L198.5,49.8L196.9,49.6L196.1,52L195.4,50L188.9,45.6L186.5,46.9L184.6,46.6L183.1,46.9L177.9,53.3L174.6,54.1L171.1,53.1L170.6,47L178.6,46L178.8,44L175.4,41.3L176.7,41.1L178.4,41.4L178.1,40.2L179,40.7L181.3,39.9L184.7,36.9L188.1,36.5L188.5,32.9L190.6,32.3L190.9,33.5L189.7,34.5L190.9,36L199.7,35.6L199.9,35.1L201.3,34.8L201.6,32.6L204.1,33L204.3,32.2L204.4,31.6L203.3,30.8L209.1,30L202.9,30.2L202.3,29.6L201.3,29.3L201.5,26.8L205.4,24.9L202.2,24.3L197.8,27.3L197.1,28.7L197.8,29.4L198.8,29.9L197.9,31L196.8,31.3L196.4,33L195.9,33.9L192.9,34.6L190.4,30.5L188.4,31.7L187,31.9L185.7,31.4L185.3,30.3L185,28L196.4,21.4L204.5,19L206.4,19L208.2,18.8L211.3,19.5L210,19.8L211.1,20.4L221.1,22.5L218.4,24L213.9,23.2L213.2,23.4L214.8,24.1L214.9,25.6L216.2,25.9L217,26.2L217.2,24.9L219.6,25.5L222.1,23.5L223,23.6L223.9,23.9L224.5,23.2L223.5,21.4L226.3,21.7L226.8,22.3L225.6,22.4L225.6,23L226.3,23.3L233.7,21.1L234.5,21.2L233.5,21.8L239.9,21.7L241.1,21.1L240,20.5L240.6,20.1L248.5,21.9L249.2,21.4L246.9,20.5L246.7,19L248.5,18.1L249.2,17.2L249.9,17L252.6,17.2L252.8,17.8L251.8,18.6L253.7,21.6L253.2,22.3L251.3,23.7L252.4,23.8L255.1,22.2L253.6,20.4L254.4,19.4L253.1,18.6L254.9,17.9L254.7,17.2L255.2,17.1L255.7,17.7L255.3,18.7L257.6,17.7L259.7,17.7L261.5,18.2L260.6,17.4L260.5,16.4L286.1,12.6L284.7,12.9ZM204.7,12.1L202.5,12.6L200.7,12.3L203.3,11.9ZM84.2,11.9L81.4,11.1L84.4,11.6ZM79.9,11.7L74.8,11.6L75.8,11.3L74.6,11.1L74.5,10.7L76.5,10.8L79.2,11.2ZM285.1,11.7L279.4,12.1L281.3,10.8L285.4,11.3ZM198.3,10.3L201.5,11L195.9,13.2L190.4,10.3L197,9.9ZM205.4,9.6L207.4,9.9L205.9,10.5L203,10.6L197.4,9.7L202.9,9.3ZM231.1,9.5L224.8,9.4L231.5,9.3ZM279.9,11.1L271.2,9.7L273.8,9L275.9,8.7L277.9,9.3L280.2,10.2ZM93,10.3L94.2,10.7L87.1,11.7L86,11.2L86.1,10.9L86.9,10.6L83.3,9.8L87.6,8.7L92.2,9.7ZM111.5,6.9L118.2,7.4L108.8,10.2L103.1,10.7L104.6,11.5L99.4,13.8L90.5,13.5L90.4,13L92.2,12.8L91.7,12.1L92.3,12L95,12.5L93.7,11.8L92,11.6L94.9,10.7L93.5,10.3L93.1,9.7L98.2,9.5L95.9,9.4L92.4,9.5L88.4,8.1L109.3,6.8ZM152.9,6.5L159.2,7.3L148.1,7.8L167.8,8.7L160,9.8L162.3,9.9L161.1,10.6L160.3,11.2L160.3,12.4L161.5,13L160,13.1L158.3,13.4L160.2,13.9L160.4,14.8L159.3,14.8L160.6,15.7L156.4,16.7L157.7,17.4L157.7,17.8L155.7,17.4L155.2,17.7L158.2,19.3L154.5,18.6L154.8,19.2L153.6,19.8L156.3,19.8L157.7,19.9L140.2,24.5L137.2,27.3L136.6,29.9L131.7,29.1L128.4,26.4L126,22.8L129.1,20.1L125.3,20.4L125.2,19.7L125.6,19.2L126.6,19.2L128.6,19.4L124.2,18.3L125.3,17.4L121.4,14.5L111.5,13.9L110.3,13.6L108.6,13L111.2,12.7L113.2,12.6L109,12.4L106.7,12L114.3,10.6L114.7,10.2L112,9.9L117.8,8.7L117.3,8.2L135.5,8.3L133.1,7.8L133.2,7.4L144.9,6.4Z"/>
                <!-- Dual-band Atmospheric Twilight & Night Umbra -->
                <path id="orbit-twilight-path" class="orbit-twilight" d=""/>
                <path id="orbit-night-path" class="orbit-night" d=""/>
                <!-- Live Sub-Solar Reticle -->
                <g id="orbit-sun-group" transform="translate(180,90)">
                  <circle class="orbit-sun-ring" cx="0" cy="0" r="4.2"/>
                  <circle class="orbit-sun-dot" cx="0" cy="0" r="1.6"/>
                  <text class="orbit-label" x="6" y="2">SOL</text>
                </g>
                <!-- Antimeridian-Safe AOS Sensor Footprint & Nadir Swath -->
                <path id="orbit-footprint" class="orbit-footprint" d=""/>
                <path id="orbit-nadir" class="orbit-nadir" d=""/>
                <!-- Past 45m & Upcoming Full-Orbit Trajectory -->
                <path id="orbit-track-past" class="orbit-path-past" d=""/>
                <path id="orbit-track-next" class="orbit-path-next" d=""/>
                <!-- Time-Ahead Waypoints (+20m, +40m, +60m) -->
                <g id="orbit-ticks-group"></g>
                <!-- Interactive Hover Crosshair -->
                <line id="orbit-hover-x" class="orbit-hover-cross" x1="0" y1="0" x2="0" y2="180"/>
                <line id="orbit-hover-y" class="orbit-hover-cross" x1="0" y1="0" x2="360" y2="0"/>
                <!-- Unit 11-Gamma Live Beacon & Heading Chevron -->
                <g id="orbit-sat-group" class="orbit-sat-group" transform="translate(180,90)">
                  <circle class="orbit-sat-ping" cx="0" cy="0" r="5"/>
                  <circle class="orbit-sat-ring" cx="0" cy="0" r="4.8"/>
                  <polygon id="orbit-sat-chevron" class="orbit-sat-chevron" points="0,-3.8 2.8,2.8 0,1.4 -2.8,2.8"/>
                </g>
                <!-- Coordinate Graticule Micro-Labels -->
                <text class="orbit-label" x="3" y="28">60N</text>
                <text class="orbit-label" x="3" y="88">0&deg;</text>
                <text class="orbit-label" x="3" y="148">60S</text>
                <text class="orbit-label" x="53" y="176">120W</text>
                <text class="orbit-label" x="176" y="176">0&deg;</text>
                <text class="orbit-label" x="293" y="176">120E</text>
              </g>
            </svg>
          </div>
          <div class="orbit-meta-rows">
            <div class="orbit-footer">
              <strong id="orbit-coords-readout">LAT -- · LON --</strong>
              <span id="orbit-sector-readout" class="orbit-sector">SECTOR: --</span>
            </div>
            <div class="orbit-footer">
              <span>422 KM · 7.66 KM/S · 51.6&deg;</span>
              <span id="orbit-transition-readout">ECL --</span>
            </div>
          </div>
        </section>

        <section id="featured-internal-log" class="internal-log-panel" aria-label="Latest Observer Internal Log">
          <div class="internal-log-header" style="margin-bottom:0.55rem;">
            <div class="internal-log-eyebrow">
              <span class="internal-log-kicker">Latest Internal Log</span>
              <span id="featured-log-id" class="log-id" style="background:var(--inference-bg);color:var(--inference);border-color:rgba(242,193,78,0.4);">{{LATEST_INTERNAL_ID}}</span>
            </div>
            <button type="button" id="toggle-internal-btn" class="internal-log-toggle" aria-expanded="false">Expand</button>
          </div>
          <div style="font-size:0.78rem;color:var(--heading);font-weight:700;margin-bottom:0.35rem;">{{LATEST_INTERNAL_TITLE}}</div>
          <div style="font-size:0.71rem;color:var(--text-muted);margin-bottom:0.55rem;">
            <span id="featured-log-status">{{LATEST_INTERNAL_STATUS}}</span> · <time id="featured-log-date" style="white-space:nowrap;">{{LATEST_INTERNAL_DATE_RANGE}}</time>
          </div>
          <div id="featured-log-body" class="internal-log-body collapsed">
            <div class="internal-log-meta-line">
              <span id="featured-log-epoch">{{LATEST_INTERNAL_EPOCH}}</span>
            </div>
            <div id="featured-log-content">{{LATEST_INTERNAL_BODY_HTML}}</div>
            <div class="internal-log-footer">
              <span id="next-synthesis-label">Next: {{NEXT_INTERNAL_SCHEDULE}}</span>
            </div>
          </div>
          <button type="button" id="view-all-internal-btn" class="internal-log-btn" style="width:100%;margin-top:0.5rem;">View All Internal Logs ({{INTERNAL_LOG_COUNT}})</button>
        </section>

        <section id="on-this-day-panel" class="otd-panel" aria-label="On This Day in the Archive" style="display:none;">
          <div class="otd-header">
            <span id="otd-kicker" class="otd-kicker">On This Day in the Archive</span>
            <button type="button" id="toggle-otd-btn" class="internal-log-toggle" aria-expanded="true">Collapse</button>
          </div>
          <ul id="otd-list" class="otd-list"></ul>
        </section>

        <section id="popular-panel" class="popular-panel" aria-label="Most Accessed Dossiers" style="display:none;">
          <div class="popular-header">
            <span class="popular-kicker">Most Accessed</span>
            <span id="popular-total" class="popular-total"></span>
          </div>
          <div id="popular-tabs" class="popular-tabs" role="tablist" aria-label="Access counter timeframe">
            <button type="button" class="pop-tab active" role="tab" aria-selected="true" data-pop-window="7d">7D</button>
            <button type="button" class="pop-tab" role="tab" aria-selected="false" data-pop-window="30d">30D</button>
            <button type="button" class="pop-tab" role="tab" aria-selected="false" data-pop-window="365d">1Y</button>
            <button type="button" class="pop-tab" role="tab" aria-selected="false" data-pop-window="all">All</button>
          </div>
          <ul id="popular-list" class="popular-list"></ul>
        </section>
      </aside>
    </div>

    <footer class="station-footer">
      <span>&copy; {{MAX_YEAR}} DIRECTIVE 88-ALPHA // OBSERVER UNIT 11-GAMMA</span>
      <span><a href="/directorate">Directorate Briefings</a> · <a href="/rss">RSS 2.0 Feed</a> · <a href="https://github.com/directive88/directive-88-alpha-v3" target="_blank" rel="noopener noreferrer">Open Source (GitHub)</a> · <a href="https://github.com/directive88/directive-88-alpha-v3/blob/main/LICENSE" target="_blank" rel="noopener noreferrer">MIT Licence</a> · <a href="https://github.com/directive88/directive-88-alpha-v3/issues/new?title=Factual+Correction+Report" target="_blank" rel="noopener noreferrer">Report Error</a> · ARCHIVE (2019–PRESENT)</span>
    </footer>
  </main>

  <div id="glossary-backdrop" class="modal-backdrop" role="dialog" aria-modal="true" aria-labelledby="glossary-modal-title">
    <div class="glossary-modal hud-frame">
      <div class="glossary-modal-header">
        <h2 id="glossary-modal-title" class="glossary-modal-title">Directive 88-Alpha // Protocol &amp; Notation Guide</h2>
        <button type="button" id="close-glossary-btn" class="internal-log-toggle">Close (Esc)</button>
      </div>
      <p class="glossary-intro">
        Directive 88-Alpha is an independent, ad-free, zero-tracker world news archive designed to strip outrage framing out of planetary reporting.
        Every intercept separates sourced empirical facts (Paragraph 1) from detached causal <span class="inference-tag">[Inference]</span> (Paragraph 2) in plain institutional Australian English.
      </p>
      <div class="glossary-item" style="margin-bottom:1rem;border-left:2px solid var(--accent);">
        <div class="glossary-term" style="margin-bottom:0.35rem;">How It Works (Transparency &amp; Provenance)</div>
        <div class="glossary-desc" style="display:flex;flex-direction:column;gap:0.45rem;">
          <span><strong>Live Telemetry (Dec 2026 to Present):</strong> Runs every 2 hours via GitHub Actions across 29 global English RSS feeds (Europe, Americas, Asia-Pacific, Middle East, Africa, markets, science, and climate). An editorial <code>SKIP</code> novelty gate refuses low-signal cycles so only genuinely major global developments are logged.</span>
          <span><strong>Curated Historical Baseline (Dec 2019 to Nov 2026):</strong> Compiled retrospectively as searchable planetary context from COVID-19 onset to present, linking each milestone to verified public reporting and primary agency records.</span>
          <span><strong>Directorate Briefings:</strong> High-clearance species-level syntheses filed on <a href="/directorate" style="color:var(--link);">/directorate</a> (quarterly historical dossiers covering 2020-Q1 through 2026-Q4; monthly live briefings starting January 2027).</span>
          <span><strong>Inspect Everything:</strong> The complete static builder, 29-feed list, and exact system prompt are public at <a href="https://github.com/directive88/directive-88-alpha-v3" target="_blank" rel="noopener noreferrer" style="color:var(--link);">github.com/directive88/directive-88-alpha-v3</a> (<a href="https://github.com/directive88/directive-88-alpha-v3/blob/main/observer_protocol.md" target="_blank" rel="noopener noreferrer" style="color:var(--link);">observer_protocol.md</a>).</span>
        </div>
      </div>
      <div class="glossary-grid">
        <div class="glossary-item">
          <div class="glossary-term">88.(Epoch).(Week).(Day)</div>
          <div class="glossary-equiv">Orbital Coordinate ID</div>
          <div class="glossary-desc">Canonical filing address for every field intercept, indexed by Roman Epoch, ISO week (01 to 52), and day (1 to 7), with -01/-02 suffixes for multi-intercept days.</div>
        </div>
        <div class="glossary-item">
          <div class="glossary-term">Epochs (I to VIII+)</div>
          <div class="glossary-equiv">Annual Observation Cycles</div>
          <div class="glossary-desc">Chronological chapters grouping the planetary record by Earth cycle year from 2020 onward (00 marks the December 2019 Founding Protocol).</div>
        </div>
        <div class="glossary-item">
          <div class="glossary-term">[Inference]</div>
          <div class="glossary-equiv">Causal Synthesis Boundary</div>
          <div class="glossary-desc">Explicit divider separating verified empirical reporting in Paragraph 1 from detached, clinical structural assessment in Paragraph 2.</div>
        </div>
        <div class="glossary-item">
          <div class="glossary-term">Verified Signals</div>
          <div class="glossary-equiv">Corroborating Outlets</div>
          <div class="glossary-desc">Direct, tracking-stripped links to named global reporting outlets and primary agency records corroborating every logged intercept.</div>
        </div>
        <div class="glossary-item">
          <div class="glossary-term">-DIG (Daily Digest)</div>
          <div class="glossary-equiv">End-of-Day Planetary Summary</div>
          <div class="glossary-desc">Automated daily synthesis compiled once per UTC day (after 22:00 UTC) whenever three or more live field intercepts are recorded.</div>
        </div>
        <div class="glossary-item">
          <div class="glossary-term">-INT (Internal Log)</div>
          <div class="glossary-equiv">Observer Calibration Audit</div>
          <div class="glossary-desc">Periodic meta-review filed Sundays evaluating structural trajectories across the completed observation window and dispatched to subscribers.</div>
        </div>
        <div class="glossary-item">
          <div class="glossary-term">DIR-&lt;CYCLE&gt;</div>
          <div class="glossary-equiv">Directorate Briefings</div>
          <div class="glossary-desc">High-clearance philosophical dossiers transmitted to the Homeworld Directorate, using uniform cycle IDs (DIR-YYYY-MM live monthly; DIR-YYYY-Qn historical quarterly).</div>
        </div>
        <div class="glossary-item">
          <div class="glossary-term">Drift Index</div>
          <div class="glossary-equiv">Semantic Calibration Metric</div>
          <div class="glossary-desc">Measured occurrences of emotive or moral vocabulary per 1,000 words across a briefing cycle, audited in every Directorate Self-Diagnostic Addendum.</div>
        </div>
      </div>
    </div>
  </div>

  <script id="d88-bootstrap" type="application/json">{{BOOTSTRAP_JSON}}</script>
  <script>
    (function () {
      const PAGE_SIZE = 25;
      const KIND_LABELS = {
        live: "Field Intercept · Live",
        historical: "Field Intercept · Archive",
        daily_digest: "Daily Planetary Digest",
        internal_log: "Observer Internal Log",
        protocol: "Founding Protocol",
      };

      function entrySlug(id) {
        return String(id || "entry").trim().replace(/[^A-Za-z0-9._-]/g, "_");
      }

      function entryPermalink(id) {
        return `${window.location.origin}/entry/${entrySlug(id)}`;
      }

      // Legacy sci-fi nickname tooltips retired under plain institutional English protocol.
      const GLOSSARY_DEFS = [];

      const state = {
        index: null,
        fullArchiveLoaded: false,
        fullArchivePromise: null,
        archiveOpen: false,
        query: "",
        epoch: "ALL",
        topic: "ALL",
        kind: "ALL",
        dateFrom: "",
        dateTo: "",
        sort: "desc",
        view: "stream",
        focusEntry: "",
        visibleCount: PAGE_SIZE,
      };

      const TOPIC_COLORS = {
        "Public Health": "#5fd7e6",
        "Geopolitics & Conflict": "#e06c75",
        "Economy & Markets": "#f2c14e",
        "AI & Tech": "#45e6a8",
        "Climate & Energy": "#e59952",
        "Science & Space": "#a78bfa",
      };

      const els = {
        toggleHow: document.getElementById("toggle-how-btn"),
        howPanel: document.getElementById("how-it-works-panel"),
        latest24hFeed: document.getElementById("latest-24h-feed"),
        latest24hPill: document.getElementById("latest-24h-pill"),
        jumpSearch: document.getElementById("jump-search-btn"),
        archiveLazyCta: document.getElementById("archive-lazy-cta"),
        archiveFeedHeader: document.getElementById("archive-feed-header"),
        exploreArchiveBtn: document.getElementById("explore-archive-btn"),
        search: document.getElementById("archive-search"),
        clearQuery: document.getElementById("clear-query-btn"),
        toggleFilters: document.getElementById("toggle-filters-btn"),
        filtersDrawer: document.getElementById("advanced-filters-drawer"),
        jumpCovid: document.getElementById("jump-covid-btn"),
        todayBriefing: document.getElementById("today-briefing-btn"),
        randomEntry: document.getElementById("random-entry-btn"),
        filterInternalLogs: document.getElementById("filter-internal-logs-btn"),
        viewAllInternal: document.getElementById("view-all-internal-btn"),
        toggleInternal: document.getElementById("toggle-internal-btn"),
        featuredLogBody: document.getElementById("featured-log-body"),
        toggleReaderPrefs: document.getElementById("toggle-reader-prefs-btn"),
        readerPrefsBar: document.getElementById("reader-prefs-bar"),
        toggleTelemetry: document.getElementById("toggle-telemetry-btn"),
        closeTelemetry: document.getElementById("close-telemetry-btn"),
        telemetryPanel: document.getElementById("telemetry-panel"),
        telemetryLegend: document.getElementById("telemetry-legend"),
        telemetryChart: document.getElementById("telemetry-chart"),
        otdPanel: document.getElementById("on-this-day-panel"),
        otdKicker: document.getElementById("otd-kicker"),
        otdList: document.getElementById("otd-list"),
        toggleOtd: document.getElementById("toggle-otd-btn"),
        popularPanel: document.getElementById("popular-panel"),
        popularTotal: document.getElementById("popular-total"),
        popularTabs: document.getElementById("popular-tabs"),
        popularList: document.getElementById("popular-list"),
        openGlossary: document.getElementById("open-glossary-btn"),
        closeGlossary: document.getElementById("close-glossary-btn"),
        glossaryBackdrop: document.getElementById("glossary-backdrop"),
        epochPills: document.getElementById("epoch-pills"),
        topicFilter: document.getElementById("topic-filter"),
        kindFilter: document.getElementById("kind-filter"),
        dateFrom: document.getElementById("date-from"),
        dateTo: document.getElementById("date-to"),
        sortOrder: document.getElementById("sort-order"),
        resetBtn: document.getElementById("reset-filters-btn"),
        focusBanner: document.getElementById("focus-banner"),
        focusBannerText: document.getElementById("focus-banner-text"),
        exitFocusBtn: document.getElementById("exit-focus-btn"),
        epochBanner: document.getElementById("epoch-banner"),
        epochBannerTitle: document.getElementById("epoch-banner-title"),
        epochBannerSubject: document.getElementById("epoch-banner-subject"),
        viewStreamBtn: document.getElementById("view-stream-btn"),
        viewDailyBtn: document.getElementById("view-daily-btn"),
        resultsSummary: document.getElementById("results-summary"),
        results: document.getElementById("archive-results"),
        pagination: document.getElementById("pagination-bar"),
      };

      function escapeHtml(str) {
        return String(str || "")
          .replace(/&/g, "&amp;")
          .replace(/</g, "&lt;")
          .replace(/>/g, "&gt;")
          .replace(/"/g, "&quot;")
          .replace(/'/g, "&#39;");
      }

      function escapeRegExp(str) {
        return str.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
      }

      function parseQueryTokens(raw) {
        const tokens = [];
        const regex = /"([^"]+)"|(\S+)/g;
        let match;
        while ((match = regex.exec(raw.trim())) !== null) {
          const term = (match[1] || match[2] || "").trim().toLowerCase();
          if (term) tokens.push(term);
        }
        return tokens;
      }

      function highlightSegment(rawSegment, tokenRegex) {
        if (!tokenRegex) return escapeHtml(rawSegment);
        let out = "";
        let lastIdx = 0;
        rawSegment.replace(tokenRegex, (match, offset) => {
          out += escapeHtml(rawSegment.slice(lastIdx, offset));
          out += '<mark class="search-hit">' + escapeHtml(match) + "</mark>";
          lastIdx = offset + match.length;
          return match;
        });
        out += escapeHtml(rawSegment.slice(lastIdx));
        return out;
      }

      function renderBodyWithTooltips(rawSegment, tokenRegex) {
        // Find non-overlapping taxonomy matches in raw text so tooltips never break HTML or search marks
        const spans = [];
        for (const item of GLOSSARY_DEFS) {
          item.pattern.lastIndex = 0;
          let m;
          while ((m = item.pattern.exec(rawSegment)) !== null) {
            const start = m.index;
            const end = start + m[0].length;
            if (!spans.some((s) => start < s.end && end > s.start)) {
              spans.push({ start, end, text: m[0], def: item.def });
            }
          }
        }
        if (spans.length === 0) return highlightSegment(rawSegment, tokenRegex);
        spans.sort((a, b) => a.start - b.start);
        let out = "";
        let cursor = 0;
        for (const sp of spans) {
          if (sp.start > cursor) {
            out += highlightSegment(rawSegment.slice(cursor, sp.start), tokenRegex);
          }
          out += `<span class="tax-term" tabindex="0" data-def="${escapeHtml(sp.def)}">${highlightSegment(sp.text, tokenRegex)}</span>`;
          cursor = sp.end;
        }
        if (cursor < rawSegment.length) {
          out += highlightSegment(rawSegment.slice(cursor), tokenRegex);
        }
        return out;
      }

      function highlightText(rawText, tokens, enableTooltips) {
        const text = String(rawText || "");
        let tokenRegex = null;
        if (tokens.length > 0) {
          const unique = Array.from(new Set(tokens)).sort((a, b) => b.length - a.length);
          tokenRegex = new RegExp(unique.map(escapeRegExp).join("|"), "gi");
        }
        return text
          .split(/(\[Inference\])/g)
          .map((part) => {
            if (part === "[Inference]") {
              return '<span class="inference-tag">' + highlightSegment(part, tokenRegex) + "</span>";
            }
            return enableTooltips ? renderBodyWithTooltips(part, tokenRegex) : highlightSegment(part, tokenRegex);
          })
          .join("");
      }

      function buildSearchHaystack(entry) {
        const signalText = (entry.signals || [])
          .map((s) => `${s.outlet || ""} ${s.url || ""}`)
          .join(" ");
        return [
          entry.id,
          entry.title,
          entry.epoch_key,
          entry.epoch_title,
          entry.month_heading,
          entry.date,
          entry.date_range,
          entry.body,
          (entry.topics || []).join(" "),
          signalText,
        ]
          .join(" ")
          .toLowerCase();
      }

      function readUrlParams() {
        const params = new URLSearchParams(window.location.search);
        if (params.has("entry")) state.focusEntry = params.get("entry") || "";
        if (params.has("q")) state.query = params.get("q") || "";
        if (params.has("epoch")) state.epoch = params.get("epoch") || "ALL";
        if (params.has("topic")) state.topic = params.get("topic") || "ALL";
        if (params.has("kind")) state.kind = params.get("kind") || "ALL";
        if (params.has("from")) state.dateFrom = params.get("from") || "";
        if (params.has("to")) state.dateTo = params.get("to") || "";
        if (params.get("sort") === "asc" || params.get("sort") === "desc") {
          state.sort = params.get("sort");
        }
        if (params.get("view") === "daily" || params.get("view") === "stream") {
          state.view = params.get("view");
        }
      }

      function syncUrlParams() {
        const params = new URLSearchParams();
        if (state.focusEntry) {
          params.set("entry", state.focusEntry);
        } else {
          if (state.query.trim()) params.set("q", state.query.trim());
          if (state.epoch !== "ALL") params.set("epoch", state.epoch);
          if (state.topic !== "ALL") params.set("topic", state.topic);
          if (state.kind !== "ALL") params.set("kind", state.kind);
          if (state.dateFrom) params.set("from", state.dateFrom);
          if (state.dateTo) params.set("to", state.dateTo);
          if (state.sort !== "desc") params.set("sort", state.sort);
          if (state.view !== "stream") params.set("view", state.view);
        }
        const qs = params.toString();
        const nextUrl = qs ? `${window.location.pathname}?${qs}` : window.location.pathname;
        window.history.replaceState(null, "", nextUrl);
      }

      function syncControlValues() {
        els.search.value = state.query;
        els.clearQuery.classList.toggle("visible", state.query.length > 0);
        if (els.topicFilter) els.topicFilter.value = state.topic;
        els.kindFilter.value = state.kind;
        els.dateFrom.value = state.dateFrom;
        els.dateTo.value = state.dateTo;
        els.sortOrder.value = state.sort;
        if (els.filterInternalLogs) {
          els.filterInternalLogs.classList.toggle("active", state.kind === "internal_log");
        }
        if (els.toggleFilters) {
          const activeFilterCount =
            (state.topic !== "ALL" ? 1 : 0) +
            (state.kind !== "ALL" ? 1 : 0) +
            (state.dateFrom ? 1 : 0) +
            (state.dateTo ? 1 : 0) +
            (state.sort !== "desc" ? 1 : 0);
          els.toggleFilters.textContent = activeFilterCount > 0 ? `Filters (${activeFilterCount})` : "Filters";
          els.toggleFilters.classList.toggle("active", activeFilterCount > 0 || (els.filtersDrawer && els.filtersDrawer.classList.contains("open")));
        }
        if (els.viewStreamBtn && els.viewDailyBtn) {
          els.viewStreamBtn.classList.toggle("active", state.view === "stream");
          els.viewDailyBtn.classList.toggle("active", state.view === "daily");
        }
        if (els.focusBanner) {
          els.focusBanner.classList.toggle("visible", Boolean(state.focusEntry));
          if (state.focusEntry) {
            els.focusBannerText.textContent = `Focused Record: ${state.focusEntry}`;
          }
        }
      }

      function populateTopics() {
        if (!state.index || !els.topicFilter) return;
        const current = state.topic;
        const options = ['<option value="ALL">All Global Topics</option>'];
        for (const tp of state.index.topics || []) {
          options.push(`<option value="${escapeHtml(tp)}">${escapeHtml(tp)}</option>`);
        }
        els.topicFilter.innerHTML = options.join("");
        els.topicFilter.value = current;
      }

      function renderEpochPills() {
        if (!state.index) return;
        const total = state.index.total_entries;
        const buttons = [
          `<button type="button" class="pill-btn ${state.epoch === "ALL" ? "active" : ""}" data-epoch="ALL">All Cycles <span class="pill-count">(${total})</span></button>`,
        ];
        for (const ep of state.index.epochs) {
          const active = state.epoch === ep.key ? "active" : "";
          buttons.push(
            `<button type="button" class="pill-btn ${active}" data-epoch="${escapeHtml(ep.key)}">${escapeHtml(ep.label)} <span class="pill-count">(${ep.count})</span></button>`
          );
        }
        els.epochPills.innerHTML = buttons.join("");
      }

      function renderEpochBanner() {
        if (!state.index || state.epoch === "ALL") {
          els.epochBanner.classList.remove("visible");
          return;
        }
        const ep = state.index.epochs.find((item) => item.key === state.epoch);
        if (!ep) {
          els.epochBanner.classList.remove("visible");
          return;
        }
        els.epochBannerTitle.textContent = ep.title;
        els.epochBannerSubject.textContent = ep.subject || "";
        els.epochBanner.classList.add("visible");
      }

      function renderCard(entry, tokens) {
        const kindClass = `kind-${entry.kind}`;
        const kindLabel = KIND_LABELS[entry.kind] || entry.kind;
        const paragraphs = String(entry.body || "")
          .split(/\n\s*\n/)
          .filter((p) => p.trim());

        const bodyHtml = paragraphs
          .map((para) => {
            const isInf = para.trim().startsWith("[Inference]");
            const cls = isInf ? "intercept-para inference-para" : "intercept-para";
            return `<p class="${cls}">${highlightText(para, tokens, true)}</p>`;
          })
          .join("");

        let signalsHtml = "";
        if (entry.signals && entry.signals.length > 0) {
          const items = entry.signals
            .map((sig) => {
              const outlet = highlightText(sig.outlet, tokens, false);
              if (sig.url) {
                const safeUrl = escapeHtml(sig.url);
                let disp = sig.url;
                try {
                  const u = new URL(sig.url);
                  const host = u.hostname.replace(/^www\./, "");
                  const path = u.pathname.replace(/\/$/, "");
                  disp = path ? `${host}${path}` : host;
                  if (disp.length > 68) disp = disp.slice(0, 65).replace(/[/-]+$/, "") + "...";
                } catch (_) {}
                return `<li><span class="sig-outlet">${outlet}</span>: <a href="${safeUrl}" target="_blank" rel="noopener noreferrer">${escapeHtml(disp)}</a></li>`;
              }
              return `<li>${outlet}</li>`;
            })
            .join("");
          const sigCount = entry.signals.length;
          const barsOn = Math.min(4, Math.max(1, sigCount));
          const sigLabel = sigCount >= 4 ? `High Corroboration (${sigCount})` : sigCount === 3 ? "Multi-Source (3)" : sigCount === 2 ? "Corroborated (2)" : "Single Signal (1)";
          let barsHtml = "";
          for (let bi = 0; bi < 4; bi++) barsHtml += bi < barsOn ? '<i class="on"></i>' : '<i></i>';
          const headingHtml = `<div class="signals-heading"><span>VERIFIED SIGNALS</span><span class="signal-meter" title="Corroboration strength: ${sigCount} linked ${sigCount === 1 ? "source" : "sources"}"><span class="sig-bars" aria-hidden="true">${barsHtml}</span><span class="sig-label">${escapeHtml(sigLabel)}</span></span></div>`;
          signalsHtml = `<div class="signals-block">${headingHtml}<ul class="signals-list">${items}</ul></div>`;
        }

        const badgeBits = [];
        for (const tp of entry.topics || []) {
          badgeBits.push(`<button type="button" class="topic-badge" data-topic="${escapeHtml(tp)}">${escapeHtml(tp)}</button>`);
        }
        const tagsHtml = badgeBits.length > 0 ? `<div class="card-tags">${badgeBits.join("")}</div>` : "";

        const contextParts = [escapeHtml(entry.epoch_title)];
        if (entry.month_heading) contextParts.push(escapeHtml(entry.month_heading));
        const statusBadge = entry.status
          ? `<span class="status-pill">Status: ${highlightText(entry.status, tokens, false)}</span>`
          : "";

        return `
          <article class="intercept-card ${kindClass}" id="entry-${escapeHtml(entry.id)}">
            <header class="card-meta">
              <div class="meta-left">
                <button type="button" class="log-id log-id-btn" data-focus="${escapeHtml(entry.id)}" title="Open direct link to this record">${highlightText(entry.id, tokens, false)}</button>
                <span class="kind-badge">${escapeHtml(kindLabel)}</span>
                ${statusBadge}
              </div>
              <div class="meta-right">
                <time class="log-time" datetime="${escapeHtml(entry.date)}">${highlightText(entry.date_range, tokens, false)}</time>
                <button type="button" class="share-btn" data-quote="${escapeHtml(entry.id)}" title="Copy ready-to-post quote snippet">Quote</button>
                <button type="button" class="share-btn" data-card="${escapeHtml(entry.id)}" title="Download 1200x675 dark-mode share card PNG">Card PNG</button>
                <button type="button" class="share-btn" data-share="${escapeHtml(entry.id)}" title="Share or copy direct link">Share</button>
              </div>
            </header>
            <div class="card-context">${contextParts.join(" // ")}</div>
            <h2 class="card-title"><a href="/entry/${escapeHtml(entrySlug(entry.id))}">${highlightText(entry.title, tokens, false)}</a></h2>
            <div class="card-body">${bodyHtml}${signalsHtml}</div>
            ${tagsHtml}
          </article>`;
      }

      function entryTimestampMs(entry) {
        if (!entry) return NaN;
        const raw = String(entry.sort_key || entry.date || "").trim();
        if (!raw) return NaN;
        if (raw.includes("T")) return Date.parse(raw);
        if (/^\d{4}-\d{2}-\d{2}$/.test(raw)) return Date.parse(`${raw}T12:00:00Z`);
        return NaN;
      }

      function isWithinLast24h(entry) {
        const ms = entryTimestampMs(entry);
        if (!Number.isFinite(ms)) return false;
        return Date.now() - ms <= 24 * 60 * 60 * 1000;
      }

      function hasActiveArchiveQuery() {
        return Boolean(
          state.focusEntry ||
          state.query.trim() ||
          state.epoch !== "ALL" ||
          state.topic !== "ALL" ||
          state.kind !== "ALL" ||
          state.dateFrom ||
          state.dateTo ||
          state.sort !== "desc" ||
          state.view !== "stream"
        );
      }

      function renderLatest24h() {
        if (!els.latest24hFeed || !state.index) return;
        const entries = (state.index.entries || []).filter((e) => e.kind !== "protocol");
        const last24h = entries.filter((e) => isWithinLast24h(e));
        const count = last24h.length;
        const countEl = document.getElementById("telemetry-24h-count");
        if (countEl) {
          countEl.textContent = `${count} ${count === 1 ? "record" : "records"}`;
        }
        let front = [];
        let label = "";
        if (count >= 2) {
          front = last24h.slice(0, 12);
          label = `${count} records · rolling 24h`;
        } else {
          front = entries.slice(0, 5);
          label = count > 0
            ? `${count} in last 24h · showing latest ${front.length}`
            : `Quiet orbital window · latest ${front.length} records`;
        }
        if (els.latest24hPill) els.latest24hPill.textContent = label;
        if (front.length > 0) {
          els.latest24hFeed.innerHTML = front.map((entry) => renderCard(entry, [])).join("");
        }
      }

      function applyUtcRollover(entries) {
        const todayUtc = new Date().toISOString().slice(0, 10);
        const fullMonths = [
          "", "January", "February", "March", "April", "May", "June",
          "July", "August", "September", "October", "November", "December"
        ];
        let liveTodayCount = 0;
        for (const entry of entries || []) {
          if (entry.kind === "live" && entry.date && entry.date !== todayUtc) {
            entry.kind = "historical";
            const parts = String(entry.date).split("-");
            const yr = parts[0] || "";
            const mo = parseInt(parts[1] || "0", 10);
            entry.month_heading = (fullMonths[mo] ? `${fullMonths[mo]} ${yr}` : yr) + " // Daily Archive";
          }
          if (entry.kind === "live") liveTodayCount += 1;
          entry._haystack = buildSearchHaystack(entry);
        }
        return liveTodayCount;
      }

      async function ensureFullArchiveLoaded() {
        if (state.fullArchiveLoaded) return state.index;
        if (state.fullArchivePromise) return state.fullArchivePromise;
        if (els.exploreArchiveBtn) {
          els.exploreArchiveBtn.disabled = true;
          els.exploreArchiveBtn.textContent = "Loading Full Archive...";
        }
        if (els.archiveFeedHeader) els.archiveFeedHeader.style.display = "flex";
        if (els.resultsSummary) els.resultsSummary.textContent = "Loading full archive index (2019–present)...";
        state.fullArchivePromise = (async () => {
          try {
            const resp = await fetch("./archive-index.json", { cache: "default" });
            if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
            const data = await resp.json();
            const liveTodayCount = applyUtcRollover(data.entries || []);
            data.live_count = liveTodayCount;
            data.archived_count = (data.entries || []).length - liveTodayCount;
            const todayUtc = new Date().toISOString().slice(0, 10);
            const countEl = document.getElementById("telemetry-record-counts");
            if (countEl) countEl.textContent = `${data.total_entries} records`;
            if (els.dateFrom && todayUtc > (els.dateFrom.max || "")) els.dateFrom.max = todayUtc;
            if (els.dateTo && todayUtc > (els.dateTo.max || "")) els.dateTo.max = todayUtc;
            state.index = data;
            state.fullArchiveLoaded = true;
            state.archiveOpen = true;
            populateTopics();
            renderLatest24h();
            renderTelemetryChart();
            renderOnThisDay();
            renderPopularViews();
            return data;
          } catch (err) {
            console.error("Failed to load archive-index.json:", err);
            if (els.resultsSummary) {
              els.resultsSummary.textContent = "Full archive unavailable offline (showing recent bootstrap records)";
            }
            if (els.exploreArchiveBtn) {
              els.exploreArchiveBtn.disabled = false;
              els.exploreArchiveBtn.textContent = "Retry Loading Archive";
            }
            return state.index;
          } finally {
            state.fullArchivePromise = null;
          }
        })();
        return state.fullArchivePromise;
      }

      function filterEntries() {
        if (!state.index) return [];
        if (state.focusEntry) {
          const target = state.focusEntry.toLowerCase();
          return state.index.entries.filter((e) => e.id.toLowerCase() === target);
        }
        const tokens = parseQueryTokens(state.query);
        const matches = state.index.entries.filter((entry) => {
          if (state.epoch !== "ALL" && entry.epoch_key !== state.epoch) return false;
          if (state.topic !== "ALL" && !(entry.topics || []).includes(state.topic)) return false;
          if (state.kind === "last24h") {
            if (entry.kind === "protocol" || !isWithinLast24h(entry)) return false;
          } else if (state.kind !== "ALL" && entry.kind !== state.kind) {
            return false;
          }
          if (state.dateFrom && entry.date < state.dateFrom) return false;
          if (state.dateTo && entry.date > state.dateTo) return false;
          if (tokens.length > 0) {
            for (const tok of tokens) {
              if (!entry._haystack || !entry._haystack.includes(tok)) return false;
            }
          }
          return true;
        });

        matches.sort((a, b) => {
          if (a.sort_key === b.sort_key) return 0;
          return state.sort === "asc"
            ? a.sort_key < b.sort_key ? -1 : 1
            : a.sort_key > b.sort_key ? -1 : 1;
        });

        return matches;
      }

      function renderDailyBriefing(matches, tokens) {
        const groups = [];
        const byDate = new Map();
        for (const entry of matches) {
          if (!byDate.has(entry.date)) {
            const g = { date: entry.date, entries: [] };
            byDate.set(entry.date, g);
            groups.push(g);
          }
          byDate.get(entry.date).entries.push(entry);
        }

        const shownDays = Math.min(state.visibleCount, groups.length);
        const slice = groups.slice(0, shownDays);
        const cards = slice.map((g, idx) => {
          const topics = Array.from(new Set(g.entries.flatMap((e) => e.topics || []))).slice(0, 4);
          const topicBadges = topics
            .map((tp) => `<button type="button" class="topic-badge" data-topic="${escapeHtml(tp)}">${escapeHtml(tp)}</button>`)
            .join("");
          const headlines = g.entries
            .map(
              (e) =>
                `<li><span class="briefing-hl-code">[${escapeHtml(e.id)}]</span>${highlightText(e.title, tokens, false)}</li>`
            )
            .join("");
          const expanded = idx === 0;
          const entriesHtml = g.entries.map((e) => renderCard(e, tokens)).join("");
          const baseCoord = g.entries[0].id.replace(/-\d+$/, "").replace(/-INT\d*$/, "");
          const showSummaryList = g.entries.length > 1;
          return `
            <section class="briefing-day">
              <header class="briefing-day-header">
                <div class="briefing-day-title">
                  <span class="log-id">${escapeHtml(g.date)}</span>
                  <span class="kind-badge">${escapeHtml(baseCoord)}</span>
                  <span>${g.entries.length} ${g.entries.length === 1 ? "report" : "reports"}</span>
                </div>
                <button type="button" class="internal-log-toggle briefing-toggle-btn" data-briefing-idx="${idx}">${expanded ? "Hide Full Reports" : "Read Full Reports"}</button>
              </header>
              ${showSummaryList ? `<ul class="briefing-headlines">${headlines}</ul>` : ""}
              ${showSummaryList && topicBadges ? `<div class="card-tags" style="margin-top:0.35rem;">${topicBadges}</div>` : ""}
              <div class="briefing-entries ${expanded ? "" : "collapsed"}" id="briefing-body-${idx}">${entriesHtml}</div>
            </section>`;
        });

        return { html: cards.join(""), totalDays: groups.length, shownDays };
      }

      function render() {
        if (!state.index) return;
        syncControlValues();
        renderEpochPills();
        renderEpochBanner();
        syncUrlParams();

        const activeQuery = hasActiveArchiveQuery();
        if (!state.archiveOpen && !activeQuery) {
          if (els.archiveLazyCta) els.archiveLazyCta.style.display = "flex";
          if (els.archiveFeedHeader) els.archiveFeedHeader.style.display = "none";
          if (els.results) els.results.innerHTML = "";
          if (els.pagination) els.pagination.innerHTML = "";
          return;
        }

        if (els.archiveLazyCta) els.archiveLazyCta.style.display = "none";
        if (els.archiveFeedHeader) els.archiveFeedHeader.style.display = "flex";

        const tokens = parseQueryTokens(state.query);
        const matches = filterEntries();
        const total = matches.length;

        if (total === 0) {
          els.resultsSummary.innerHTML = `<strong>0</strong> matching records found across ${state.index.total_entries} indexed entries`;
          els.results.innerHTML =
            '<article class="intercept-card empty-state"><p>NO ARCHIVE RECORDS MATCH THE CURRENT QUERY PARAMETERS. TRY BROADENING YOUR KEYWORDS OR RESETTING FILTERS.</p></article>';
          els.pagination.innerHTML = "";
          return;
        }

        if (state.view === "daily" && !state.focusEntry) {
          const daily = renderDailyBriefing(matches, tokens);
          els.resultsSummary.innerHTML = `Daily Briefing: showing <strong>${daily.shownDays}</strong> of <strong>${daily.totalDays}</strong> days (${total} total records)`;
          els.results.innerHTML = daily.html;
          if (daily.shownDays < daily.totalDays) {
            const rem = daily.totalDays - daily.shownDays;
            els.pagination.innerHTML = `<button type="button" id="load-more-btn" class="load-more-btn">Load ${Math.min(PAGE_SIZE, rem)} More Days (${rem} remaining)</button>`;
          } else {
            els.pagination.innerHTML = "";
          }
          return;
        }

        const shown = Math.min(state.visibleCount, total);
        const slice = matches.slice(0, shown);
        const spanText =
          state.sort === "asc"
            ? `${slice[0].date} → ${slice[slice.length - 1].date}`
            : `${slice[slice.length - 1].date} → ${slice[0].date}`;

        els.resultsSummary.innerHTML = `Showing <strong>${shown}</strong> of <strong>${total}</strong> matching records (<span style="white-space:nowrap;">${escapeHtml(spanText)}</span>)`;
        els.results.innerHTML = slice.map((entry) => renderCard(entry, tokens)).join("");

        if (shown < total) {
          const remaining = total - shown;
          const nextBatch = Math.min(PAGE_SIZE, remaining);
          let buttons = `<button type="button" id="load-more-btn" class="load-more-btn">Load ${nextBatch} More (${remaining} remaining)</button>`;
          if (total <= 200) {
            buttons += `<button type="button" id="show-all-btn" class="load-more-btn">Show All ${total}</button>`;
          }
          els.pagination.innerHTML = buttons;
        } else {
          els.pagination.innerHTML = "";
        }
      }

      async function openArchiveAndRender(scrollToArchive) {
        state.archiveOpen = true;
        await ensureFullArchiveLoaded();
        render();
        if (scrollToArchive && els.archiveFeedHeader) {
          window.scrollTo({ top: els.archiveFeedHeader.getBoundingClientRect().top + window.scrollY - 24, behavior: "smooth" });
        }
      }

      if (els.exploreArchiveBtn) {
        els.exploreArchiveBtn.addEventListener("click", () => openArchiveAndRender(false));
      }

      if (els.jumpSearch) {
        els.jumpSearch.addEventListener("click", () => {
          els.search.scrollIntoView({ behavior: "smooth", block: "center" });
          els.search.focus();
        });
      }

      if (els.toggleHow && els.howPanel) {
        els.toggleHow.addEventListener("click", () => {
          const open = els.howPanel.classList.toggle("open");
          els.toggleHow.setAttribute("aria-expanded", String(open));
          els.toggleHow.classList.toggle("active", open);
        });
      }

      let searchTimer = null;
      els.search.addEventListener("focus", () => {
        if (!state.fullArchiveLoaded && !state.fullArchivePromise) {
          ensureFullArchiveLoaded();
        }
      });
      els.search.addEventListener("input", () => {
        state.query = els.search.value;
        state.visibleCount = PAGE_SIZE;
        els.clearQuery.classList.toggle("visible", state.query.length > 0);
        clearTimeout(searchTimer);
        searchTimer = setTimeout(async () => {
          if (state.query.trim()) {
            await openArchiveAndRender(false);
          } else {
            render();
          }
        }, 110);
      });

      els.clearQuery.addEventListener("click", () => {
        state.query = "";
        state.visibleCount = PAGE_SIZE;
        render();
        els.search.focus();
      });

      els.epochPills.addEventListener("click", async (ev) => {
        const btn = ev.target.closest("[data-epoch]");
        if (!btn) return;
        state.epoch = btn.dataset.epoch;
        state.visibleCount = PAGE_SIZE;
        await openArchiveAndRender(false);
      });

      if (els.topicFilter) {
        els.topicFilter.addEventListener("change", async () => {
          state.focusEntry = "";
          state.topic = els.topicFilter.value;
          state.visibleCount = PAGE_SIZE;
          await openArchiveAndRender(false);
        });
      }

      els.kindFilter.addEventListener("change", async () => {
        state.focusEntry = "";
        state.kind = els.kindFilter.value;
        state.visibleCount = PAGE_SIZE;
        await openArchiveAndRender(false);
      });

      els.dateFrom.addEventListener("change", async () => {
        state.dateFrom = els.dateFrom.value;
        state.visibleCount = PAGE_SIZE;
        await openArchiveAndRender(false);
      });

      els.dateTo.addEventListener("change", async () => {
        state.dateTo = els.dateTo.value;
        state.visibleCount = PAGE_SIZE;
        await openArchiveAndRender(false);
      });

      els.sortOrder.addEventListener("change", async () => {
        state.sort = els.sortOrder.value;
        state.visibleCount = PAGE_SIZE;
        await openArchiveAndRender(false);
      });

      function copyTextToClipboard(text) {
        if (navigator.clipboard && navigator.clipboard.writeText) {
          return navigator.clipboard.writeText(text).catch(() => {});
        }
        const ta = document.createElement("textarea");
        ta.value = text;
        ta.style.position = "fixed";
        ta.style.opacity = "0";
        document.body.appendChild(ta);
        ta.select();
        try { document.execCommand("copy"); } catch (_) {}
        ta.remove();
        return Promise.resolve();
      }

      function wrapCanvasLines(ctx, text, maxWidth, maxLines) {
        const words = String(text || "").replace(/\s+/g, " ").trim().split(" ");
        const lines = [];
        let cur = "";
        for (const w of words) {
          const next = cur ? cur + " " + w : w;
          if (ctx.measureText(next).width > maxWidth && cur) {
            lines.push(cur);
            cur = w;
            if (lines.length >= maxLines) break;
          } else {
            cur = next;
          }
        }
        if (cur && lines.length < maxLines) {
          lines.push(cur);
        } else if (lines.length === maxLines && words.length > 0) {
          const last = lines[maxLines - 1];
          lines[maxLines - 1] = last.length > 3 ? last.replace(/[.,;:\s]+$/, "") + "..." : last;
        }
        return lines;
      }

      function downloadShareCardPng(entry) {
        const W = 1200;
        const H = 675;
        const canvas = document.createElement("canvas");
        canvas.width = W;
        canvas.height = H;
        const ctx = canvas.getContext("2d");
        if (!ctx) return;

        const isInternal = entry.kind === "internal_log";
        const accent = isInternal ? "#f2c14e" : "#45e6a8";

        // Background
        ctx.fillStyle = "#070b0a";
        ctx.fillRect(0, 0, W, H);

        // Subtle orbital grid
        ctx.strokeStyle = "rgba(69, 230, 168, 0.06)";
        ctx.lineWidth = 1;
        for (let x = 0; x < W; x += 40) {
          ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, H); ctx.stroke();
        }
        for (let y = 0; y < H; y += 40) {
          ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke();
        }

        // Main card frame
        const pad = 44;
        ctx.fillStyle = "#0c1412";
        ctx.fillRect(pad, pad, W - pad * 2, H - pad * 2);
        ctx.strokeStyle = isInternal ? "rgba(242, 193, 78, 0.55)" : "#2e6052";
        ctx.lineWidth = 2;
        ctx.strokeRect(pad, pad, W - pad * 2, H - pad * 2);

        // Top accent bar
        ctx.fillStyle = accent;
        ctx.fillRect(pad, pad, W - pad * 2, 5);

        const mono = '"Cascadia Code", "JetBrains Mono", Consolas, monospace';
        const innerX = pad + 42;
        const innerW = W - (pad + 42) * 2;

        // Top status header
        ctx.fillStyle = accent;
        ctx.beginPath();
        ctx.arc(innerX + 6, pad + 44, 6, 0, Math.PI * 2);
        ctx.fill();

        ctx.font = `700 18px ${mono}`;
        ctx.fillStyle = accent;
        ctx.fillText(
          isInternal ? "DIRECTIVE 88-ALPHA // OBSERVER INTERNAL LOG" : "DIRECTIVE 88-ALPHA // ORBITAL INTERCEPT",
          innerX + 22,
          pad + 50
        );

        ctx.font = `600 18px ${mono}`;
        ctx.fillStyle = "#84a498";
        const dateStr = String(entry.date_range || entry.date || "");
        const dateW = ctx.measureText(dateStr).width;
        ctx.fillText(dateStr, W - pad - 42 - dateW, pad + 50);

        // Coordinate badge pill
        const idText = `[${entry.id}]`;
        ctx.font = `700 20px ${mono}`;
        const idW = ctx.measureText(idText).width + 22;
        ctx.fillStyle = isInternal ? "rgba(242, 193, 78, 0.14)" : "rgba(69, 230, 168, 0.14)";
        ctx.fillRect(innerX, pad + 72, idW, 34);
        ctx.strokeStyle = accent;
        ctx.lineWidth = 1;
        ctx.strokeRect(innerX, pad + 72, idW, 34);
        ctx.fillStyle = accent;
        ctx.fillText(idText, innerX + 11, pad + 96);

        // Headline
        ctx.font = `700 30px ${mono}`;
        ctx.fillStyle = "#f0faf6";
        const hlLines = wrapCanvasLines(ctx, entry.title, innerW, 2);
        let y = pad + 150;
        for (const ln of hlLines) {
          ctx.fillText(ln, innerX, y);
          y += 38;
        }

        // Split Fact vs [Inference]
        const paras = String(entry.body || "").split(/\n\s*\n/).map((p) => p.trim()).filter(Boolean);
        const factPara = paras.find((p) => !p.startsWith("[Inference]")) || "";
        const infPara = paras.find((p) => p.startsWith("[Inference]")) || (paras.length > 1 ? paras[1] : "");

        y += 10;
        if (factPara) {
          ctx.font = `400 20px ${mono}`;
          ctx.fillStyle = "#d7e7e0";
          const factLines = wrapCanvasLines(ctx, factPara, innerW, infPara ? 4 : 7);
          for (const ln of factLines) {
            ctx.fillText(ln, innerX, y);
            y += 30;
          }
          y += 14;
        }

        if (infPara && y < H - pad - 120) {
          ctx.font = `400 19px ${mono}`;
          const maxInfLines = Math.max(2, Math.floor((H - pad - 105 - y) / 28));
          const infLines = wrapCanvasLines(ctx, infPara, innerW - 34, Math.min(4, maxInfLines));
          const boxH = infLines.length * 28 + 26;
          ctx.fillStyle = "rgba(242, 193, 78, 0.08)";
          ctx.fillRect(innerX, y - 20, innerW, boxH);
          ctx.fillStyle = "#f2c14e";
          ctx.fillRect(innerX, y - 20, 4, boxH);
          ctx.fillStyle = "#f4e6c2";
          let iy = y + 8;
          for (const ln of infLines) {
            ctx.fillText(ln, innerX + 20, iy);
            iy += 28;
          }
        }

        // Footer divider & watermark
        const footY = H - pad - 30;
        ctx.strokeStyle = "#1e3a32";
        ctx.lineWidth = 1;
        ctx.beginPath();
        ctx.moveTo(innerX, footY - 26);
        ctx.lineTo(W - pad - 42, footY - 26);
        ctx.stroke();

        ctx.font = `600 17px ${mono}`;
        ctx.fillStyle = "#45e6a8";
        ctx.fillText("directive88.org", innerX, footY);

        ctx.fillStyle = "#84a498";
        const rightFoot = "OBSERVER UNIT 11-GAMMA // SOL-3 ARCHIVE";
        ctx.fillText(rightFoot, W - pad - 42 - ctx.measureText(rightFoot).width, footY);

        const link = document.createElement("a");
        link.download = `directive-88-${entry.id.replace(/[^a-zA-Z0-9._-]/g, "_")}.png`;
        link.href = canvas.toDataURL("image/png");
        link.click();
      }

      async function handleFeedClick(ev) {
        const quoteBtn = ev.target.closest(".share-btn[data-quote]");
        if (quoteBtn && state.index) {
          const id = quoteBtn.dataset.quote;
          const entry = state.index.entries.find((e) => e.id === id);
          if (entry) {
            const url = entryPermalink(id);
            const paras = String(entry.body || "").split(/\n\s*\n/).map((p) => p.trim()).filter(Boolean);
            const inf = paras.find((p) => p.startsWith("[Inference]")) || paras[0] || "";
            const snippet = inf.length > 220 ? inf.slice(0, 217).replace(/\s+\S*$/, "").replace(/[.,;:\s]+$/, "") + "..." : inf;
            const text = `[${entry.id}] ${entry.title}\n\n${snippet}\n\n${url}`;
            copyTextToClipboard(text);
            trackEntryView(id);
            const orig = quoteBtn.textContent;
            quoteBtn.textContent = "Quoted!";
            setTimeout(() => { quoteBtn.textContent = orig; }, 1400);
          }
          return;
        }

        const cardBtn = ev.target.closest(".share-btn[data-card]");
        if (cardBtn && state.index) {
          const id = cardBtn.dataset.card;
          const entry = state.index.entries.find((e) => e.id === id);
          if (entry) {
            downloadShareCardPng(entry);
            trackEntryView(id);
            const orig = cardBtn.textContent;
            cardBtn.textContent = "Saved!";
            setTimeout(() => { cardBtn.textContent = orig; }, 1400);
          }
          return;
        }

        const shareBtn = ev.target.closest(".share-btn[data-share]");
        if (shareBtn) {
          const id = shareBtn.dataset.share;
          const url = entryPermalink(id);
          const entry = state.index ? state.index.entries.find((e) => e.id === id) : null;
          trackEntryView(id);
          if (navigator.share) {
            try {
              await navigator.share({
                title: entry ? `${entry.title} · Directive 88-Alpha` : `Directive 88-Alpha [${id}]`,
                text: entry ? `[${entry.id}] ${entry.title}` : `Directive 88-Alpha [${id}]`,
                url,
              });
              return;
            } catch (err) {
              if (err && err.name === "AbortError") return;
            }
          }
          copyTextToClipboard(url);
          const orig = shareBtn.textContent;
          shareBtn.textContent = "Copied!";
          setTimeout(() => { shareBtn.textContent = orig; }, 1400);
          return;
        }

        const focusBtn = ev.target.closest(".log-id-btn[data-focus]");
        if (focusBtn) {
          state.focusEntry = focusBtn.dataset.focus;
          trackEntryView(state.focusEntry);
          await openArchiveAndRender(false);
          if (els.focusBanner) {
            window.scrollTo({ top: els.focusBanner.getBoundingClientRect().top + window.scrollY - 24, behavior: "smooth" });
          }
          return;
        }

        const toggleBriefing = ev.target.closest(".briefing-toggle-btn[data-briefing-idx]");
        if (toggleBriefing) {
          const idx = toggleBriefing.dataset.briefingIdx;
          const bodyEl = document.getElementById(`briefing-body-${idx}`);
          if (bodyEl) {
            const collapsed = bodyEl.classList.toggle("collapsed");
            toggleBriefing.textContent = collapsed ? "Read Full Reports" : "Hide Full Reports";
          }
          return;
        }

        const topicBtn = ev.target.closest(".topic-badge[data-topic]");
        if (topicBtn) {
          const chosen = topicBtn.dataset.topic;
          state.focusEntry = "";
          state.topic = state.topic === chosen ? "ALL" : chosen;
          state.visibleCount = PAGE_SIZE;
          await openArchiveAndRender(false);
          window.scrollTo({ top: els.search.getBoundingClientRect().top + window.scrollY - 24, behavior: "smooth" });
          return;
        }
      }

      if (els.results) els.results.addEventListener("click", handleFeedClick);
      if (els.latest24hFeed) els.latest24hFeed.addEventListener("click", handleFeedClick);

      els.pagination.addEventListener("click", (ev) => {
        if (ev.target.id === "load-more-btn") {
          state.visibleCount += PAGE_SIZE;
          render();
        } else if (ev.target.id === "show-all-btn") {
          state.visibleCount = 10000;
          render();
        }
      });

      els.resetBtn.addEventListener("click", () => {
        state.focusEntry = "";
        state.query = "";
        state.epoch = "ALL";
        state.topic = "ALL";
        state.kind = "ALL";
        state.dateFrom = "";
        state.dateTo = "";
        state.sort = "desc";
        state.view = "stream";
        state.visibleCount = PAGE_SIZE;
        render();
      });

      if (els.exitFocusBtn) {
        els.exitFocusBtn.addEventListener("click", () => {
          state.focusEntry = "";
          render();
        });
      }

      if (els.viewStreamBtn) {
        els.viewStreamBtn.addEventListener("click", async () => {
          state.focusEntry = "";
          state.view = "stream";
          state.visibleCount = PAGE_SIZE;
          await openArchiveAndRender(false);
        });
      }

      if (els.viewDailyBtn) {
        els.viewDailyBtn.addEventListener("click", async () => {
          state.focusEntry = "";
          state.view = "daily";
          state.visibleCount = PAGE_SIZE;
          await openArchiveAndRender(false);
        });
      }

      if (els.todayBriefing) {
        els.todayBriefing.addEventListener("click", async () => {
          state.focusEntry = "";
          state.query = "";
          state.epoch = "ALL";
          state.topic = "ALL";
          state.kind = "ALL";
          state.dateFrom = "";
          state.dateTo = "";
          state.sort = "desc";
          state.view = "daily";
          state.visibleCount = PAGE_SIZE;
          await openArchiveAndRender(true);
        });
      }

      if (els.jumpCovid) {
        els.jumpCovid.addEventListener("click", async () => {
          state.focusEntry = "";
          state.query = "";
          state.epoch = "ALL";
          state.topic = "ALL";
          state.kind = "ALL";
          state.dateFrom = "2019-12-24";
          state.dateTo = "2020-12-31";
          state.sort = "asc";
          state.view = "stream";
          state.visibleCount = PAGE_SIZE;
          await openArchiveAndRender(true);
        });
      }

      function openGlossaryModal() {
        if (els.glossaryBackdrop) els.glossaryBackdrop.classList.add("open");
      }

      function closeGlossaryModal() {
        if (els.glossaryBackdrop) els.glossaryBackdrop.classList.remove("open");
      }

      if (els.openGlossary) els.openGlossary.addEventListener("click", openGlossaryModal);
      if (els.closeGlossary) els.closeGlossary.addEventListener("click", closeGlossaryModal);
      if (els.glossaryBackdrop) {
        els.glossaryBackdrop.addEventListener("click", (ev) => {
          if (ev.target === els.glossaryBackdrop) closeGlossaryModal();
        });
      }

      async function showInternalLogs(scrollToFeed) {
        if (state.kind === "internal_log" && !scrollToFeed) {
          state.kind = "ALL";
        } else {
          state.kind = "internal_log";
          state.epoch = "ALL";
        }
        state.visibleCount = PAGE_SIZE;
        await openArchiveAndRender(Boolean(scrollToFeed));
      }

      if (els.filterInternalLogs) {
        els.filterInternalLogs.addEventListener("click", () => showInternalLogs(true));
      }

      if (els.viewAllInternal) {
        els.viewAllInternal.addEventListener("click", () => showInternalLogs(true));
      }

      if (els.toggleFilters && els.filtersDrawer) {
        els.toggleFilters.addEventListener("click", () => {
          const isOpen = els.filtersDrawer.classList.toggle("open");
          els.toggleFilters.setAttribute("aria-expanded", String(isOpen));
          syncControlValues();
        });
      }

      if (els.toggleInternal && els.featuredLogBody) {
        els.toggleInternal.addEventListener("click", () => {
          const isCollapsed = els.featuredLogBody.classList.toggle("collapsed");
          els.toggleInternal.textContent = isCollapsed ? "Expand" : "Collapse";
          els.toggleInternal.setAttribute("aria-expanded", String(!isCollapsed));
        });
      }

      document.addEventListener("keydown", (ev) => {
        if (ev.key === "Escape" && els.glossaryBackdrop && els.glossaryBackdrop.classList.contains("open")) {
          closeGlossaryModal();
          return;
        }
        if (ev.key === "/" && document.activeElement !== els.search && document.activeElement.tagName !== "INPUT" && document.activeElement.tagName !== "SELECT") {
          ev.preventDefault();
          els.search.scrollIntoView({ behavior: "smooth", block: "center" });
          els.search.focus();
        } else if (ev.key === "Escape" && document.activeElement === els.search && state.query) {
          state.query = "";
          state.visibleCount = PAGE_SIZE;
          render();
        }
      });

      const VALID_THEMES = new Set(["phosphor", "amber", "slate", "violet", "dark", "manual"]);

      function loadReaderPrefs() {
        try {
          const raw = window.localStorage.getItem("d88_reader_prefs");
          if (!raw) return { theme: "phosphor", size: "normal", font: "sans", scan: "off" };
          const parsed = JSON.parse(raw);
          return {
            theme: VALID_THEMES.has(parsed.theme) ? parsed.theme : "phosphor",
            size: parsed.size === "large" ? "large" : "normal",
            font: parsed.font === "mono" ? "mono" : "sans",
            scan: parsed.scan === "on" ? "on" : "off",
          };
        } catch (_) {
          return { theme: "phosphor", size: "normal", font: "sans", scan: "off" };
        }
      }

      const readerPrefs = loadReaderPrefs();

      function applyReaderPrefs() {
        document.documentElement.dataset.theme = readerPrefs.theme;
        document.body.classList.toggle("text-large", readerPrefs.size === "large");
        document.body.classList.toggle("font-sans", readerPrefs.font === "sans");
        document.body.classList.toggle("no-scanlines", readerPrefs.scan === "off" || readerPrefs.theme === "manual");
        if (els.readerPrefsBar) {
          els.readerPrefsBar.querySelectorAll("[data-pref-theme]").forEach((b) => {
            b.classList.toggle("active", b.dataset.prefTheme === readerPrefs.theme);
          });
          els.readerPrefsBar.querySelectorAll("[data-pref-size]").forEach((b) => {
            b.classList.toggle("active", b.dataset.prefSize === readerPrefs.size);
          });
          els.readerPrefsBar.querySelectorAll("[data-pref-font]").forEach((b) => {
            b.classList.toggle("active", b.dataset.prefFont === readerPrefs.font);
          });
          els.readerPrefsBar.querySelectorAll("[data-pref-scan]").forEach((b) => {
            b.classList.toggle("active", b.dataset.prefScan === readerPrefs.scan);
          });
        }
        try {
          window.localStorage.setItem("d88_reader_prefs", JSON.stringify(readerPrefs));
        } catch (_) {}
      }

      function initOrbitalTelemetry() {
        const sweepEl = document.getElementById("next-sweep-countdown");
        const subEl = document.getElementById("orbital-subpoint");
        const readoutEl = document.getElementById("orbit-coords-readout");
        const sectorEl = document.getElementById("orbit-sector-readout");
        const transEl = document.getElementById("orbit-transition-readout");
        const orbitNumEl = document.getElementById("orbit-num-badge");
        const phaseBadge = document.getElementById("orbit-phase-badge");
        const twilightEl = document.getElementById("orbit-twilight-path");
        const nightEl = document.getElementById("orbit-night-path");
        const sunGroup = document.getElementById("orbit-sun-group");
        const footprintEl = document.getElementById("orbit-footprint");
        const nadirEl = document.getElementById("orbit-nadir");
        const pastEl = document.getElementById("orbit-track-past");
        const nextEl = document.getElementById("orbit-track-next");
        const ticksGroup = document.getElementById("orbit-ticks-group");
        const satGroup = document.getElementById("orbit-sat-group");
        const chevronEl = document.getElementById("orbit-sat-chevron");
        const svgWrap = document.getElementById("orbit-svg-wrap");
        const svgEl = document.getElementById("orbit-svg");
        const hoverX = document.getElementById("orbit-hover-x");
        const hoverY = document.getElementById("orbit-hover-y");
        if (!sweepEl && !subEl && !satGroup) return;

        const DEG = Math.PI / 180;
        const INC = 51.6;
        const PERIOD_SEC = 92.8 * 60;
        const EPOCH0_MS = Date.UTC(2019, 11, 1, 0, 0, 0);
        const EARTH_ROT_DEG_PER_SEC = 360 / 86164;
        const REDUCED_MOTION = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
        let hoverState = null;

        function subpointAt(ms) {
          const tSec = ms / 1000;
          const phase = ((tSec % PERIOD_SEC) / PERIOD_SEC) * Math.PI * 2;
          const lat = Math.asin(Math.sin(INC * DEG) * Math.sin(phase)) / DEG;
          const orbitLon = Math.atan2(Math.cos(INC * DEG) * Math.sin(phase), Math.cos(phase)) / DEG;
          let lon = (orbitLon - tSec * EARTH_ROT_DEG_PER_SEC + 115.0) % 360;
          if (lon > 180) lon -= 360;
          if (lon < -180) lon += 360;
          return { lat, lon };
        }

        function solarSubpoint(ms) {
          const d = new Date(ms);
          const startOfYear = Date.UTC(d.getUTCFullYear(), 0, 1);
          const dayOfYear = (ms - startOfYear) / 86400000 + 1;
          const dec = -23.44 * Math.cos(((2 * Math.PI) / 365.24) * (dayOfYear + 10));
          const utcHours = d.getUTCHours() + d.getUTCMinutes() / 60 + d.getUTCSeconds() / 3600;
          let sunLon = (12 - utcHours) * 15;
          while (sunLon > 180) sunLon -= 360;
          while (sunLon < -180) sunLon += 360;
          return { lat: dec, lon: sunLon };
        }

        function isSunlit(sat, sun) {
          const sLat = sat.lat * DEG, sLon = sat.lon * DEG;
          const uLat = sun.lat * DEG, uLon = sun.lon * DEG;
          const cosAng = Math.sin(sLat) * Math.sin(uLat) + Math.cos(sLat) * Math.cos(uLat) * Math.cos(sLon - uLon);
          return cosAng > -0.34;
        }

        function nextLightTransitionMin(nowMs, curSunlit) {
          const sun = solarSubpoint(nowMs);
          for (let m = 1; m <= 94; m++) {
            if (isSunlit(subpointAt(nowMs + m * 60000), sun) !== curSunlit) return m;
          }
          return null;
        }

        function sectorFor(lat, lon) {
          if (lat >= 15 && lat <= 70 && lon >= -165 && lon <= -52) return "NORTH AMERICA";
          if (lat >= -56 && lat < 15 && lon >= -85 && lon <= -34) return "SOUTH AMERICA";
          if (lat >= 36 && lat <= 71 && lon >= -12 && lon <= 40) return "EUROPE";
          if (lat >= -36 && lat < 36 && lon >= -18 && lon <= 52) return "AFRICA";
          if (lat >= 12 && lat <= 42 && lon >= 34 && lon <= 63) return "MIDDLE EAST";
          if (lat >= 6 && lat <= 36 && lon > 63 && lon <= 95) return "SOUTH ASIA";
          if (lat >= 18 && lat <= 55 && lon > 95 && lon <= 150) return "EAST ASIA";
          if (lat >= -10 && lat < 18 && lon > 95 && lon <= 145) return "SE ASIA";
          if (lat >= 42 && lat <= 75 && lon > 40 && lon <= 180) return "EURASIA";
          if (lat >= -47 && lat <= -10 && lon >= 112 && lon <= 179) return "OCEANIA";
          if (lat < -56) return "SOUTHERN OCEAN";
          if (lat > 66) return "ARCTIC SECTOR";
          if (lon >= -75 && lon <= 20) return lat >= 0 ? "N. ATLANTIC" : "S. ATLANTIC";
          if (lon > 20 && lon <= 115) return "INDIAN OCEAN";
          return lat >= 0 ? "N. PACIFIC" : "S. PACIFIC";
        }

        function groundDistKm(a, b) {
          const dLat = (b.lat - a.lat) * DEG;
          const dLon = (b.lon - a.lon) * DEG;
          const h = Math.sin(dLat / 2) ** 2 + Math.cos(a.lat * DEG) * Math.cos(b.lat * DEG) * Math.sin(dLon / 2) ** 2;
          return Math.round(2 * 6371 * Math.asin(Math.min(1, Math.sqrt(h))));
        }

        function toSvg(pt) {
          return { x: pt.lon + 180, y: 90 - pt.lat };
        }

        function formatLatLon(lat, lon) {
          return `${Math.abs(lat).toFixed(1)}°${lat >= 0 ? "N" : "S"} · ${Math.abs(lon).toFixed(1)}°${lon >= 0 ? "E" : "W"}`;
        }

        function buildTrackPath(startMs, endMs, steps) {
          let d = "";
          let prevX = null;
          for (let i = 0; i <= steps; i++) {
            const ms = startMs + ((endMs - startMs) * i) / steps;
            const pt = toSvg(subpointAt(ms));
            const cmd = prevX === null || Math.abs(pt.x - prevX) > 150 ? "M" : "L";
            d += `${cmd}${pt.x.toFixed(1)},${pt.y.toFixed(1)} `;
            prevX = pt.x;
          }
          return d.trim();
        }

        function buildTerminatorPath(sun, zenithShiftDeg) {
          const decRad = (Math.abs(sun.lat) < 0.25 ? (sun.lat >= 0 ? 0.25 : -0.25) : sun.lat) * DEG;
          const sinD = Math.sin(decRad);
          const cosD = Math.cos(decRad);
          const target = Math.sin(-zenithShiftDeg * DEG);
          const pts = [];
          for (let lon = -180; lon <= 180; lon += 4) {
            const h = (lon - sun.lon) * DEG;
            // Solve sin(lat)*sinD + cos(lat)*cosD*cos(h) = target
            const a = sinD;
            const b = cosD * Math.cos(h);
            const r = Math.hypot(a, b);
            let lat;
            if (r < 1e-6) {
              lat = sun.lat >= 0 ? -90 : 90;
            } else {
              const clamped = Math.max(-1, Math.min(1, target / r));
              const base = Math.atan2(a, b);
              // Pick root closest to standard terminator
              const r1 = Math.asin(clamped) - Math.atan2(b, a);
              const r2 = Math.PI - Math.asin(clamped) - Math.atan2(b, a);
              const norm = (v) => {
                while (v > Math.PI / 2) v -= Math.PI;
                while (v < -Math.PI / 2) v += Math.PI;
                return v;
              };
              const ref = Math.atan(-Math.cos(h) / Math.tan(decRad));
              const c1 = norm(r1), c2 = norm(r2);
              lat = (Math.abs(c1 - ref) <= Math.abs(c2 - ref) ? c1 : c2) / DEG;
            }
            pts.push(`${(lon + 180).toFixed(1)},${(90 - lat).toFixed(1)}`);
          }
          const nightEdgeY = sun.lat >= 0 ? "180" : "0";
          return `M0,${nightEdgeY} L${pts.join(" L")} L360,${nightEdgeY} Z`;
        }

        function buildClosedFootprintPath(sat, radiusDeg) {
          const lat1 = sat.lat * DEG;
          const lon1 = sat.lon * DEG;
          const ang = radiusDeg * DEG;
          const pts = [];
          for (let b = 0; b < 48; b++) {
            const brng = (b * 7.5) * DEG;
            const lat2 = Math.asin(Math.sin(lat1) * Math.cos(ang) + Math.cos(lat1) * Math.sin(ang) * Math.cos(brng));
            let lon2 = lon1 + Math.atan2(Math.sin(brng) * Math.sin(ang) * Math.cos(lat1), Math.cos(ang) - Math.sin(lat1) * Math.sin(lat2));
            let lonDeg = lon2 / DEG;
            while (lonDeg > 180) lonDeg -= 360;
            while (lonDeg < -180) lonDeg += 360;
            pts.push({ x: lonDeg + 180, y: 90 - lat2 / DEG });
          }
          // Check for antimeridian split
          let splits = 0;
          for (let i = 0; i < pts.length; i++) {
            const nxt = pts[(i + 1) % pts.length];
            if (Math.abs(nxt.x - pts[i].x) > 150) splits += 1;
          }
          if (splits === 0) {
            return "M" + pts.map((p) => `${p.x.toFixed(1)},${p.y.toFixed(1)}`).join(" L") + " Z";
          }
          // Render two clean clipped rings shifted +/-360 so clipPath cuts cleanly at 0 and 360!
          const unwrap = [pts[0]];
          for (let i = 1; i < pts.length; i++) {
            let x = pts[i].x;
            while (x - unwrap[i - 1].x > 180) x -= 360;
            while (x - unwrap[i - 1].x < -180) x += 360;
            unwrap.push({ x, y: pts[i].y });
          }
          const mk = (shift) => "M" + unwrap.map((p) => `${(p.x + shift).toFixed(1)},${p.y.toFixed(1)}`).join(" L") + " Z";
          return `${mk(0)} ${mk(360)} ${mk(-360)}`;
        }

        function formatNextSweep(nowMs) {
          const now = new Date(nowMs);
          const curUtcMin = now.getUTCHours() * 60 + now.getUTCMinutes();
          const curSec = now.getUTCSeconds();
          let nextSweepMin = Math.floor(curUtcMin / 120) * 120 + 15;
          if (nextSweepMin < curUtcMin || (nextSweepMin === curUtcMin && curSec > 0)) {
            nextSweepMin += 120;
          }
          let diffSec = (nextSweepMin - curUtcMin) * 60 - curSec;
          if (diffSec < 0) diffSec += 7200;
          const hh = String(Math.floor(diffSec / 3600)).padStart(2, "0");
          const mm = String(Math.floor((diffSec % 3600) / 60)).padStart(2, "0");
          const ss = String(diffSec % 60).padStart(2, "0");
          return `${hh}h ${mm}m ${ss}s`;
        }

        let lastCur = subpointAt(Date.now());
        let lastTrackDraw = 0;
        let lastSolarDraw = 0;
        let lastFootprintDraw = 0;
        let lastTransDraw = 0;
        let lastSunlitState = null;

        function renderReadout() {
          if (hoverState && readoutEl && sectorEl) {
            const dist = groundDistKm(lastCur, hoverState);
            readoutEl.textContent = `CUR ${formatLatLon(hoverState.lat, hoverState.lon)}`;
            sectorEl.textContent = `RNG ${dist.toLocaleString()} KM`;
            return;
          }
          if (readoutEl) readoutEl.textContent = formatLatLon(lastCur.lat, lastCur.lon);
          if (sectorEl) sectorEl.textContent = `OVER: ${sectorFor(lastCur.lat, lastCur.lon)}`;
        }

        if (svgEl && svgWrap) {
          svgEl.addEventListener("mousemove", (ev) => {
            const rect = svgEl.getBoundingClientRect();
            if (!rect.width || !rect.height) return;
            const x = Math.max(0, Math.min(360, ((ev.clientX - rect.left) / rect.width) * 360));
            const y = Math.max(0, Math.min(180, ((ev.clientY - rect.top) / rect.height) * 180));
            hoverState = { lat: 90 - y, lon: x - 180 };
            svgWrap.classList.add("hovering");
            if (hoverX) { hoverX.setAttribute("x1", x.toFixed(1)); hoverX.setAttribute("x2", x.toFixed(1)); }
            if (hoverY) { hoverY.setAttribute("y1", y.toFixed(1)); hoverY.setAttribute("y2", y.toFixed(1)); }
            renderReadout();
          });
          svgEl.addEventListener("mouseleave", () => {
            hoverState = null;
            svgWrap.classList.remove("hovering");
            renderReadout();
          });
        }

        function updateTelemetry(forceFull = false) {
          if (!forceFull && document.hidden) return;
          const nowMs = Date.now();
          if (sweepEl) sweepEl.textContent = formatNextSweep(nowMs);

          const cur = subpointAt(nowMs);
          lastCur = cur;
          const ahead = subpointAt(nowMs + 15000);
          const sun = solarSubpoint(nowMs);
          const sunlit = isSunlit(cur, sun);

          const orbitNum = Math.floor((nowMs - EPOCH0_MS) / (PERIOD_SEC * 1000));
          if (orbitNumEl) orbitNumEl.textContent = `ORB #${orbitNum.toLocaleString()}`;
          if (subEl) subEl.textContent = formatLatLon(cur.lat, cur.lon).replace(" · ", " ");
          if (phaseBadge) {
            phaseBadge.textContent = sunlit ? "SUNLIT" : "ECLIPSE";
            phaseBadge.classList.toggle("eclipse", !sunlit);
          }
          if (transEl && (forceFull || sunlit !== lastSunlitState || nowMs - lastTransDraw > 15000)) {
            lastTransDraw = nowMs;
            lastSunlitState = sunlit;
            const mins = nextLightTransitionMin(nowMs, sunlit);
            transEl.textContent = mins ? `${sunlit ? "ECL IN" : "SUN IN"} ${mins}M` : "POLAR DAY";
          }
          renderReadout();

          const xy = toSvg(cur);
          const xy2 = toSvg(ahead);
          let dx = xy2.x - xy.x;
          if (dx > 180) dx -= 360;
          if (dx < -180) dx += 360;
          const dy = xy2.y - xy.y;
          const headingDeg = (Math.atan2(dy, dx) / DEG) + 90;

          if (satGroup) {
            satGroup.setAttribute("transform", `translate(${xy.x.toFixed(1)},${xy.y.toFixed(1)})`);
          }
          if (chevronEl) {
            chevronEl.setAttribute("transform", `rotate(${headingDeg.toFixed(1)})`);
          }
          if (forceFull || nowMs - lastFootprintDraw > 3000) {
            lastFootprintDraw = nowMs;
            if (footprintEl) {
              footprintEl.setAttribute("d", buildClosedFootprintPath(cur, 20));
            }
            if (nadirEl) {
              nadirEl.setAttribute("d", buildClosedFootprintPath(cur, 6.5));
            }
          }

          if (nightEl && twilightEl && (forceFull || nowMs - lastSolarDraw > 30000)) {
            lastSolarDraw = nowMs;
            twilightEl.setAttribute("d", buildTerminatorPath(sun, 0));
            nightEl.setAttribute("d", buildTerminatorPath(sun, 8));
            if (sunGroup) {
              const sxy = toSvg(sun);
              sunGroup.setAttribute("transform", `translate(${sxy.x.toFixed(1)},${sxy.y.toFixed(1)})`);
            }
          }

          if (pastEl && nextEl && (forceFull || nowMs - lastTrackDraw > 15000)) {
            lastTrackDraw = nowMs;
            pastEl.setAttribute("d", buildTrackPath(nowMs - 45 * 60000, nowMs, 64));
            nextEl.setAttribute("d", buildTrackPath(nowMs, nowMs + 92 * 60000, 110));
            if (ticksGroup) {
              const marks = [20, 40, 60].map((m) => {
                const mxy = toSvg(subpointAt(nowMs + m * 60000));
                const lx = mxy.x > 334 ? mxy.x - 19 : mxy.x + 3.5;
                const ly = mxy.y < 12 ? mxy.y + 7 : mxy.y - 3;
                return (
                  `<circle class="orbit-tick-dot" cx="${mxy.x.toFixed(1)}" cy="${mxy.y.toFixed(1)}" r="1.5"/>` +
                  `<text class="orbit-tick-label" x="${lx.toFixed(1)}" y="${ly.toFixed(1)}">+${m}M</text>`
                );
              });
              ticksGroup.innerHTML = marks.join("");
            }
          }
        }

        updateTelemetry(true);
        if (!REDUCED_MOTION) {
          window.setInterval(() => updateTelemetry(false), 1000);
          document.addEventListener("visibilitychange", () => {
            if (!document.hidden) updateTelemetry(true);
          });
        }
      }

      function renderTelemetryChart() {
        if (!state.index || !els.telemetryChart || !els.telemetryLegend) return;
        const topics = state.index.topics || Object.keys(TOPIC_COLORS);
        els.telemetryLegend.innerHTML = topics
          .map((tp) => {
            const color = TOPIC_COLORS[tp] || "#45e6a8";
            return `<button type="button" class="legend-pill" data-chart-topic="${escapeHtml(tp)}"><span class="legend-dot" style="background:${color};"></span>${escapeHtml(tp)}</button>`;
          })
          .join("");

        const epochs = (state.index.epochs || []).filter((ep) => ep.key !== "0");
        const rows = epochs.map((ep) => {
          const epEntries = state.index.entries.filter((e) => e.epoch_key === ep.key && e.kind !== "protocol");
          const counts = {};
          let totalMentions = 0;
          for (const tp of topics) counts[tp] = 0;
          for (const e of epEntries) {
            for (const tp of e.topics || []) {
              if (tp in counts) {
                counts[tp] += 1;
                totalMentions += 1;
              }
            }
          }
          const segs = topics
            .filter((tp) => counts[tp] > 0)
            .map((tp) => {
              const pct = totalMentions > 0 ? ((counts[tp] / totalMentions) * 100).toFixed(1) : 0;
              const color = TOPIC_COLORS[tp] || "#45e6a8";
              const tip = `${ep.label}: ${tp} - ${counts[tp]} (${pct}%)`;
              return `<span class="chart-seg" role="img" aria-label="${escapeHtml(tip)}" style="width:${pct}%;background:${color};" title="${escapeHtml(tip)}"></span>`;
            })
            .join("");
          return `
            <button type="button" class="chart-row" data-chart-epoch="${escapeHtml(ep.key)}" title="Filter archive to ${escapeHtml(ep.label)}">
              <span class="chart-label">${escapeHtml(ep.label)}</span>
              <span class="chart-bar-track">${segs}</span>
              <span class="chart-count">${epEntries.length}</span>
            </button>`;
        });
        const headerRow = `<div class="chart-header-row" aria-hidden="true"><span>Epoch</span><span>Topic Distribution</span><span>Entries</span></div>`;
        els.telemetryChart.innerHTML = headerRow + rows.join("");
      }

      function renderOnThisDay() {
        if (!state.index || !els.otdPanel || !els.otdList) return;
        const now = new Date();
        const curYear = now.getUTCFullYear();
        const monthNames = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
        const targetDayOfYear = Math.floor(
          (Date.UTC(2024, now.getUTCMonth(), now.getUTCDate()) - Date.UTC(2024, 0, 1)) / 86400000
        );

        const bestByYear = new Map();
        for (const e of state.index.entries) {
          if (e.kind !== "historical" || e.year >= curYear) continue;
          const parts = String(e.date || "").split("-").map(Number);
          if (parts.length !== 3) continue;
          const entryDoy = Math.floor(
            (Date.UTC(2024, parts[1] - 1, parts[2]) - Date.UTC(2024, 0, 1)) / 86400000
          );
          let diff = Math.abs(entryDoy - targetDayOfYear);
          diff = Math.min(diff, 366 - diff);
          if (diff <= 5) {
            const prev = bestByYear.get(e.year);
            if (!prev || diff < prev.diff) {
              bestByYear.set(e.year, { diff, entry: e });
            }
          }
        }

        const picked = Array.from(bestByYear.entries())
          .sort((a, b) => b[0] - a[0])
          .map((pair) => pair[1].entry);

        if (picked.length === 0) {
          els.otdPanel.style.display = "none";
          return;
        }

        const labelDate = `${monthNames[now.getUTCMonth()]} ${String(now.getUTCDate()).padStart(2, "0")} UTC`;
        els.otdKicker.textContent = `Near ${labelDate} (±5d) · ${picked.length}`;
        els.otdList.innerHTML = picked
          .map(
            (e) =>
              `<li><button type="button" class="otd-item-btn" data-otd-focus="${escapeHtml(e.id)}"><span class="otd-year">${escapeHtml(e.date)}</span><span class="otd-code">[${escapeHtml(e.id)}]</span><span class="otd-headline">${escapeHtml(e.title)}</span></button></li>`
          )
          .join("");
        els.otdPanel.style.display = "block";
      }

      if (els.toggleReaderPrefs && els.readerPrefsBar) {
        els.toggleReaderPrefs.addEventListener("click", () => {
          els.readerPrefsBar.classList.toggle("open");
        });
        els.readerPrefsBar.addEventListener("click", (ev) => {
          const bTheme = ev.target.closest("[data-pref-theme]");
          if (bTheme) { readerPrefs.theme = bTheme.dataset.prefTheme; applyReaderPrefs(); return; }
          const bSize = ev.target.closest("[data-pref-size]");
          if (bSize) { readerPrefs.size = bSize.dataset.prefSize; applyReaderPrefs(); return; }
          const bFont = ev.target.closest("[data-pref-font]");
          if (bFont) { readerPrefs.font = bFont.dataset.prefFont; applyReaderPrefs(); return; }
          const bScan = ev.target.closest("[data-pref-scan]");
          if (bScan) { readerPrefs.scan = bScan.dataset.prefScan; applyReaderPrefs(); return; }
        });
      }

      if (els.toggleTelemetry && els.telemetryPanel) {
        els.toggleTelemetry.addEventListener("click", async () => {
          const isOpen = els.telemetryPanel.classList.toggle("open");
          if (isOpen && !state.fullArchiveLoaded) {
            await ensureFullArchiveLoaded();
            renderTelemetryChart();
          }
        });
      }

      if (els.closeTelemetry && els.telemetryPanel) {
        els.closeTelemetry.addEventListener("click", () => {
          els.telemetryPanel.classList.remove("open");
        });
      }

      if (els.telemetryPanel) {
        els.telemetryPanel.addEventListener("click", async (ev) => {
          const epBtn = ev.target.closest("[data-chart-epoch]");
          if (epBtn) {
            state.focusEntry = "";
            state.epoch = epBtn.dataset.chartEpoch;
            state.visibleCount = PAGE_SIZE;
            await openArchiveAndRender(true);
            return;
          }
          const tpBtn = ev.target.closest("[data-chart-topic]");
          if (tpBtn) {
            state.focusEntry = "";
            state.topic = state.topic === tpBtn.dataset.chartTopic ? "ALL" : tpBtn.dataset.chartTopic;
            state.visibleCount = PAGE_SIZE;
            await openArchiveAndRender(true);
          }
        });
      }

      if (els.toggleOtd && els.otdList) {
        els.toggleOtd.addEventListener("click", () => {
          const collapsed = els.otdList.classList.toggle("collapsed");
          els.toggleOtd.textContent = collapsed ? "Expand" : "Collapse";
          els.toggleOtd.setAttribute("aria-expanded", String(!collapsed));
        });
      }

      const popularState = {
        activeWindow: "7d",
        data: null,
      };

      function formatCompactViews(n) {
        const num = Number(n || 0);
        if (num >= 1000000) return (num / 1000000).toFixed(1).replace(/\.0$/, "") + "M";
        if (num >= 1000) return (num / 1000).toFixed(1).replace(/\.0$/, "") + "k";
        return String(num);
      }

      function trackEntryView(entryId) {
        try {
          if (!entryId || navigator.webdriver || document.visibilityState === "prerender") return;
          if (!window.location.protocol.startsWith("http")) return;
          const sk = "d88_v_" + entryId;
          if (window.sessionStorage.getItem(sk)) return;
          window.sessionStorage.setItem(sk, "1");
          fetch("/api/views", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ id: entryId }),
            keepalive: true,
          }).catch(() => {});
        } catch (_) {}
      }

      function renderPopularViews() {
        if (!els.popularPanel || !els.popularList || !popularState.data || !state.index) return;
        const windows = popularState.data.windows || {};
        const allInfo = windows.all || { total_views: 0, items: [] };
        if (!allInfo.total_views || !(allInfo.items && allInfo.items.length)) {
          els.popularPanel.style.display = "none";
          return;
        }

        const winKey = windows[popularState.activeWindow] ? popularState.activeWindow : "all";
        const win = windows[winKey] || allInfo;
        const byId = new Map((state.index.entries || []).map((e) => [e.id, e]));

        if (els.popularTabs) {
          els.popularTabs.querySelectorAll(".pop-tab").forEach((btn) => {
            const active = btn.dataset.popWindow === winKey;
            btn.classList.toggle("active", active);
            btn.setAttribute("aria-selected", String(active));
          });
        }

        if (els.popularTotal) {
          const tot = Number(win.total_views || 0);
          els.popularTotal.textContent = `${formatCompactViews(tot)} ${tot === 1 ? "read" : "reads"}`;
        }

        const resolved = (win.items || [])
          .map((row) => ({ entry: byId.get(row.id), views: Number(row.views || 0) }))
          .filter((item) => item.entry && item.views > 0);

        if (resolved.length === 0) {
          if (!state.fullArchiveLoaded) {
            els.popularPanel.style.display = "none";
            return;
          }
          els.popularList.innerHTML = `<li class="pop-empty">No accesses logged in this window yet.</li>`;
        } else {
          els.popularList.innerHTML = resolved
            .map(
              (item, idx) =>
                `<li><button type="button" class="pop-item-btn" data-pop-focus="${escapeHtml(item.entry.id)}">` +
                `<span class="pop-rank">#${idx + 1}</span>` +
                `<span class="pop-code">[${escapeHtml(item.entry.id)}]</span>` +
                `<span class="pop-count">${escapeHtml(formatCompactViews(item.views))} ${item.views === 1 ? "view" : "views"}</span>` +
                `<span class="pop-headline">${escapeHtml(item.entry.title)}</span>` +
                `</button></li>`
            )
            .join("");
        }

        els.popularPanel.style.display = "block";
      }

      async function loadPopularViews() {
        if (!els.popularPanel || !window.location.protocol.startsWith("http")) return;
        try {
          const resp = await fetch("/api/views", { cache: "default" });
          if (!resp.ok) return;
          const data = await resp.json();
          if (!data || !data.ok || !data.windows) return;
          popularState.data = data;
          if (!(data.windows["7d"] && data.windows["7d"].items && data.windows["7d"].items.length)) {
            popularState.activeWindow = "all";
          }
          renderPopularViews();
        } catch (_) {}
      }

      if (els.popularTabs) {
        els.popularTabs.addEventListener("click", (ev) => {
          const tab = ev.target.closest("[data-pop-window]");
          if (!tab) return;
          popularState.activeWindow = tab.dataset.popWindow;
          renderPopularViews();
        });
      }

      if (els.popularList) {
        els.popularList.addEventListener("click", async (ev) => {
          const btn = ev.target.closest("[data-pop-focus]");
          if (!btn) return;
          state.focusEntry = btn.dataset.popFocus;
          trackEntryView(state.focusEntry);
          await openArchiveAndRender(false);
          if (els.focusBanner) {
            window.scrollTo({ top: els.focusBanner.getBoundingClientRect().top + window.scrollY - 24, behavior: "smooth" });
          }
        });
      }

      if (els.otdList) {
        els.otdList.addEventListener("click", async (ev) => {
          const btn = ev.target.closest("[data-otd-focus]");
          if (!btn) return;
          state.focusEntry = btn.dataset.otdFocus;
          trackEntryView(state.focusEntry);
          await openArchiveAndRender(false);
          if (els.focusBanner) {
            window.scrollTo({ top: els.focusBanner.getBoundingClientRect().top + window.scrollY - 24, behavior: "smooth" });
          }
        });
      }

      if (els.randomEntry) {
        els.randomEntry.addEventListener("click", async () => {
          await ensureFullArchiveLoaded();
          if (!state.index) return;
          const pool = state.index.entries.filter((e) => e.kind !== "protocol" && e.id !== state.focusEntry);
          if (pool.length === 0) return;
          const pick = pool[Math.floor(Math.random() * pool.length)];
          state.focusEntry = pick.id;
          trackEntryView(state.focusEntry);
          await openArchiveAndRender(false);
          if (els.focusBanner) {
            window.scrollTo({ top: els.focusBanner.getBoundingClientRect().top + window.scrollY - 24, behavior: "smooth" });
          }
        });
      }

      function wireSubscribePanels() {
        const TURNSTILE_SITEKEY = "0x4AAAAAAG3I7USRee23uxYV";
        const tsSlots = [];

        function renderAllTurnstile() {
          if (typeof window.turnstile === "undefined") return;
          const isLight = document.documentElement.getAttribute("data-theme") === "manual";
          tsSlots.forEach((slot) => {
            if (!slot || slot.dataset.tsWidgetId) return;
            const widgetId = window.turnstile.render(slot, {
              sitekey: TURNSTILE_SITEKEY,
              action: "subscribe",
              theme: isLight ? "light" : "dark",
              appearance: "interaction-only",
              size: "flexible",
              callback: (token) => { slot.dataset.tsToken = token || ""; },
              "expired-callback": () => { slot.dataset.tsToken = ""; },
              "error-callback": () => { slot.dataset.tsToken = ""; },
            });
            slot.dataset.tsWidgetId = String(widgetId);
          });
        }
        window.onD88TurnstileLoad = renderAllTurnstile;

        document.querySelectorAll(".subscribe-panel").forEach((panel) => {
          const form = panel.querySelector(".js-subscribe-form");
          if (!form) return;
          const emailInput = form.querySelector('input[name="email"]');
          const hpInput = form.querySelector('input[name="website"]');
          const cadenceInput = form.querySelector('input[name="cadence"]');
          const submitBtn = form.querySelector('button[type="submit"]');
          const statusEl = panel.querySelector(".subscribe-status");
          const cadenceBtns = panel.querySelectorAll(".cadence-btn");
          const tsSlot = form.querySelector(".turnstile-slot");
          if (tsSlot) tsSlots.push(tsSlot);

          cadenceBtns.forEach((btn) => {
            btn.addEventListener("click", () => {
              const chosen = btn.dataset.cadence || "weekly";
              if (cadenceInput) cadenceInput.value = chosen;
              cadenceBtns.forEach((other) => {
                const active = other === btn;
                other.classList.toggle("active", active);
                other.setAttribute("aria-checked", String(active));
              });
            });
          });

          form.addEventListener("submit", async (ev) => {
            ev.preventDefault();
            if (!emailInput || !submitBtn || !statusEl) return;
            const email = emailInput.value.trim();
            const cadence = (cadenceInput && cadenceInput.value) || "weekly";
            if (!email || !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email)) {
              statusEl.className = "subscribe-status err";
              statusEl.textContent = "Please enter a valid email address.";
              return;
            }
            if (tsSlot && !tsSlot.dataset.tsWidgetId && typeof window.turnstile !== "undefined") {
              renderAllTurnstile();
            }
            const liveToken =
              (tsSlot && tsSlot.dataset.tsToken) ||
              (tsSlot && tsSlot.dataset.tsWidgetId && typeof window.turnstile !== "undefined"
                ? window.turnstile.getResponse(tsSlot.dataset.tsWidgetId) || ""
                : "");
            if (!liveToken) {
              statusEl.className = "subscribe-status err";
              statusEl.textContent = "Completing human verification. Please click Subscribe again in a moment.";
              return;
            }
            submitBtn.disabled = true;
            submitBtn.textContent = "Sending link...";
            statusEl.className = "subscribe-status";
            statusEl.textContent = "Sending confirmation link...";
            try {
              const resp = await fetch("/api/subscribe", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                  email,
                  cadence,
                  website: hpInput ? hpInput.value : "",
                  source: form.dataset.subSource || "index",
                  "cf-turnstile-response": liveToken,
                }),
              });
              const data = await resp.json().catch(() => ({}));
              if (resp.ok && data.ok) {
                statusEl.className = "subscribe-status ok";
                statusEl.textContent = data.message || "Check your inbox to confirm your briefing subscription.";
                emailInput.value = "";
              } else {
                statusEl.className = "subscribe-status err";
                statusEl.textContent = data.error || "Could not subscribe right now. Please try again.";
              }
            } catch (_) {
              statusEl.className = "subscribe-status err";
              statusEl.textContent = "Service temporarily unreachable. Please try again shortly.";
            } finally {
              if (tsSlot) {
                tsSlot.dataset.tsToken = "";
                if (tsSlot.dataset.tsWidgetId && typeof window.turnstile !== "undefined") {
                  try { window.turnstile.reset(tsSlot.dataset.tsWidgetId); } catch (_) {}
                }
              }
              submitBtn.disabled = false;
              submitBtn.textContent = "Subscribe Free";
            }
          });
        });

        if (typeof window.turnstile !== "undefined") renderAllTurnstile();
      }

      function wireMobileMenu() {
        const menuBtn = document.getElementById("mobile-menu-btn");
        const drawer = document.getElementById("mobile-nav-drawer");
        if (!menuBtn || !drawer) return;

        function setOpen(open) {
          drawer.classList.toggle("open", open);
          menuBtn.classList.toggle("active", open);
          menuBtn.setAttribute("aria-expanded", String(open));
          menuBtn.innerHTML = open ? "&#10005; Close" : "&#9776; Menu";
        }

        menuBtn.addEventListener("click", () => {
          setOpen(!drawer.classList.contains("open"));
        });

        drawer.addEventListener("click", async (ev) => {
          const btn = ev.target.closest("[data-mobile-action]");
          if (!btn) return;
          const action = btn.dataset.mobileAction;
          setOpen(false);
          if (action === "subscribe") {
            const target = document.getElementById("mobile-inline-conversion") || document.getElementById("subscribe-panel");
            if (target) {
              target.scrollIntoView({ behavior: "smooth", block: "center" });
              const inp = target.querySelector('input[type="email"]');
              if (inp) setTimeout(() => inp.focus(), 250);
            }
          } else if (action === "search") {
            if (els.search) {
              els.search.scrollIntoView({ behavior: "smooth", block: "center" });
              els.search.focus();
            }
          } else if (action === "how") {
            if (els.toggleHow) els.toggleHow.click();
          } else if (action === "reader") {
            if (els.readerPrefsBar) els.readerPrefsBar.classList.toggle("open");
          } else if (action === "telemetry") {
            if (els.toggleTelemetry) els.toggleTelemetry.click();
          } else if (action === "glossary") {
            openGlossaryModal();
          } else if (action === "internal-logs") {
            await showInternalLogs(true);
          } else if (action === "daily-view") {
            if (els.todayBriefing) els.todayBriefing.click();
          } else if (action === "random") {
            if (els.randomEntry) els.randomEntry.click();
          } else if (action === "covid") {
            if (els.jumpCovid) els.jumpCovid.click();
          }
        });
      }

      async function boot() {
        applyReaderPrefs();
        initOrbitalTelemetry();
        wireSubscribePanels();
        wireMobileMenu();
        readUrlParams();

        const bootEl = document.getElementById("d88-bootstrap");
        if (bootEl) {
          try {
            const bootData = JSON.parse(bootEl.textContent || "{}");
            applyUtcRollover(bootData.entries || []);
            state.index = bootData;
            populateTopics();
            renderEpochPills();
            renderLatest24h();
            renderOnThisDay();
            render();
            loadPopularViews();
          } catch (err) {
            console.error("Failed to parse bootstrap data:", err);
          }
        }

        if (hasActiveArchiveQuery()) {
          if (state.focusEntry) trackEntryView(state.focusEntry);
          await openArchiveAndRender(false);
        }
      }

      boot();
    })();
  </script>
  <script src="https://challenges.cloudflare.com/turnstile/v0/api.js?onload=onD88TurnstileLoad&render=explicit" async defer></script>
</body>
</html>
"""


