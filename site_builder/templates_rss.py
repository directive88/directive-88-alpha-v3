"""HTML template for the styled browser RSS preview page (site/rss.html)."""

RSS_PAGE_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en-AU">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="theme-color" content="#070b0a">
  <meta name="color-scheme" content="dark light">
  <title>RSS Feed · Directive 88-Alpha</title>
  <meta name="description" content="Subscribe to Directive 88-Alpha via RSS 2.0 for daily global news intercepts, weekly summaries, and Directorate synthesis briefings.">
  <meta name="robots" content="max-image-preview:large">
  <meta property="og:site_name" content="Directive 88-Alpha">
  <meta property="og:title" content="RSS Feed · Directive 88-Alpha">
  <meta property="og:description" content="Subscribe to Directive 88-Alpha via RSS 2.0 for daily global news intercepts, weekly summaries, and Directorate synthesis briefings.">
  <meta property="og:type" content="website">
  <meta property="og:url" content="https://directive88.org/rss">
  <meta property="og:image" content="https://directive88.org/og-card.jpg">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:image" content="https://directive88.org/og-card.jpg">
  <link rel="canonical" href="https://directive88.org/rss">
  <link rel="alternate" type="application/rss+xml" title="Directive 88-Alpha Global News Feed" href="https://directive88.org/feed.xml">
  <link rel="icon" href="/favicon.ico" sizes="32x32">
  <link rel="icon" type="image/png" sizes="32x32" href="/favicon-32x32.png">
  <link rel="icon" type="image/png" sizes="48x48" href="/favicon-48x48.png">
  <link rel="icon" type="image/png" sizes="96x96" href="/favicon-96x96.png">
  <link rel="icon" type="image/svg+xml" href="/favicon.svg">
  <link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">
  <link rel="manifest" href="/site.webmanifest">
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

    * { box-sizing: border-box; margin: 0; padding: 0; }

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
    body.font-sans .otd-headline {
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

    .terminal-shell { max-width: 980px; margin: 0 auto; }

    .station-header {
      background: var(--surface);
      border: 1px solid var(--border-bright);
      border-top: 3px solid var(--accent);
      padding: 1.5rem 1.75rem;
      margin-bottom: 1.5rem;
      box-shadow: 0 12px 32px rgba(0, 0, 0, 0.45);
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

    .status-indicator { display: inline-flex; align-items: center; gap: 0.5rem; }

    .pulse-dot {
      width: 8px;
      height: 8px;
      border-radius: 50%;
      background: var(--accent);
      box-shadow: 0 0 8px var(--accent);
      display: inline-block;
    }

    .util-bar { display: flex; flex-wrap: wrap; gap: 0.5rem; align-items: center; }

    .util-btn {
      background: var(--surface-alt);
      color: var(--accent);
      border: 1px solid var(--border-bright);
      font-family: var(--mono);
      font-size: 0.72rem;
      padding: 0.28rem 0.7rem;
      text-decoration: none;
      cursor: pointer;
      letter-spacing: 0.05em;
      text-transform: uppercase;
      transition: background 0.15s ease, border-color 0.15s ease;
    }

    .util-btn:hover { background: var(--accent-dim); border-color: var(--accent); }

    .util-btn.secondary {
      color: var(--cyan);
      border-color: rgba(95, 215, 230, 0.4);
      background: var(--cyan-dim);
    }

    .util-btn.secondary:hover {
      background: rgba(95, 215, 230, 0.22);
      border-color: var(--cyan);
    }

    .station-brand-row {
      display: flex;
      align-items: center;
      gap: 0.7rem;
      margin-bottom: 0.38rem;
    }

    .station-logo {
      width: 38px;
      height: 38px;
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

    .station-subtitle { font-size: 0.88rem; color: var(--text-muted); margin-bottom: 1.15rem; }

    .rss-subscribe-box {
      background: var(--surface-alt);
      border: 1px solid var(--border);
      padding: 1rem 1.1rem;
      display: flex;
      flex-direction: column;
      gap: 0.75rem;
    }

    .rss-url-row {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 0.55rem;
    }

    .rss-url-code {
      flex: 1;
      min-width: 240px;
      background: var(--inset);
      color: var(--accent);
      border: 1px solid var(--border-bright);
      padding: 0.48rem 0.7rem;
      font-size: 0.82rem;
      word-break: break-all;
    }

    .rss-meta-row {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 0.6rem;
      font-size: 0.76rem;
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

    .feed-section-header strong { color: var(--accent); }

    .intercept-feed { display: flex; flex-direction: column; gap: 1.15rem; }

    .intercept-card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-left: 3px solid var(--accent);
      padding: 1.25rem 1.45rem;
    }

    .intercept-card.kind-internal_log {
      border-left-color: var(--inference);
      background: linear-gradient(90deg, rgba(242, 193, 78, 0.045), var(--surface) 38%);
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

    .meta-left { display: flex; flex-wrap: wrap; align-items: center; gap: 0.45rem; }

    .log-id {
      background: var(--accent-dim);
      color: var(--accent);
      border: 1px solid var(--border-bright);
      padding: 0.14rem 0.48rem;
      font-weight: 700;
      letter-spacing: 0.05em;
      text-decoration: none;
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

    .status-pill {
      font-size: 0.68rem;
      letter-spacing: 0.06em;
      text-transform: uppercase;
      color: var(--inference);
      background: var(--inference-bg);
      border: 1px solid rgba(242, 193, 78, 0.42);
      padding: 0.14rem 0.48rem;
    }

    .log-time { color: var(--text-muted); letter-spacing: 0.03em; }
    .card-context { font-size: 0.76rem; color: var(--text-muted); margin-bottom: 0.55rem; }
    .card-title { font-size: 0.96rem; font-weight: 700; margin-bottom: 0.65rem; }
    .card-title a { color: var(--heading); text-decoration: none; }
    .card-title a:hover { color: var(--accent); text-decoration: underline; }
    .intercept-para { font-size: 0.92rem; margin-bottom: 0.85rem; color: var(--text); }
    .intercept-para:last-child { margin-bottom: 0; }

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
    }

    .signals-block { margin-top: 0.95rem; padding-top: 0.8rem; border-top: 1px solid var(--border); }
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
    .signals-list { list-style: none; display: flex; flex-direction: column; gap: 0.3rem; font-size: 0.8rem; }
    .signals-list li { color: var(--text-muted); word-break: break-word; }
    .sig-outlet { color: var(--text); font-weight: 600; }
    .signals-list a { color: var(--link); text-decoration: none; overflow-wrap: break-word; }
    .signals-list a:hover { text-decoration: underline; }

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
      max-width: 260px;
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

    .card-tags { display: flex; flex-wrap: wrap; gap: 0.35rem; margin-top: 0.85rem; }
    .topic-badge {
      font-size: 0.68rem;
      color: var(--accent);
      background: var(--accent-dim);
      border: 1px solid var(--border-bright);
      padding: 0.12rem 0.45rem;
      text-decoration: none;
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

    .station-footer a { color: var(--accent); text-decoration: none; }
    .station-footer a:hover { text-decoration: underline; }

    @media (max-width: 980px) {
      .workspace-grid {
        grid-template-columns: 1fr;
      }

      .orbital-sidebar {
        position: static;
      }
    }

    @media (max-width: 640px) {
      body { padding: 1rem 0.65rem 2.5rem; }
      .station-header, .intercept-card { padding: 1rem; }
      .intercept-para { font-size: 0.88rem; }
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
  </style>
</head>
<body>
  <main class="terminal-shell">
    <header class="station-header hud-frame">
      <div class="status-bar">
        <span class="status-indicator"><span class="pulse-dot"></span>RSS 2.0 TELEMETRY UPLINK // SOL-3 HIGH ORBIT</span>
        <div class="util-bar">
          <a href="/directorate" class="util-btn">Directorate</a>
          <a href="./index.html" class="util-btn">Return to Full Archive</a>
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
        <h1 class="station-title">DIRECTIVE 88-ALPHA // RSS FEED</h1>
      </div>
      <p class="station-subtitle">Subscribe in any RSS reader app (Feedly, Inoreader, NetNewsWire, Reeder) to receive automated world-news intercepts every two hours plus weekly Observer Internal Logs.</p>
      <div class="rss-subscribe-box">
        <div class="rss-url-row">
          <code id="rss-feed-url" class="rss-url-code">{{FEED_URL}}</code>
          <button type="button" id="copy-rss-btn" class="util-btn">Copy RSS URL</button>
          <a href="./feed.xml" class="util-btn secondary" target="_blank" rel="noopener noreferrer">Raw XML</a>
        </div>
        <div class="rss-meta-row">
          <div class="util-bar">
            <a href="https://feedly.com/i/subscription/feed%2Fhttps%3A%2F%2Fdirective88.org%2Ffeed.xml" class="util-btn" target="_blank" rel="noopener noreferrer">Open in Feedly</a>
            <a href="https://www.inoreader.com/feed/https%3A%2F%2Fdirective88.org%2Ffeed.xml" class="util-btn" target="_blank" rel="noopener noreferrer">Open in Inoreader</a>
          </div>
          <span>Last Sync: {{LAST_SYNC}}</span>
        </div>
      </div>
    </header>

    <div class="feed-section-header">
      <span>Latest <strong>{{ITEM_COUNT}}</strong> Broadcast Intercepts in Feed</span>
      <span>Protocol: Grounded + Causal Inference</span>
    </div>

    <section class="intercept-feed" aria-label="RSS Feed Preview">
{{RSS_CARDS}}
    </section>

    <footer class="station-footer">
      <span>&copy; {{MAX_YEAR}} DIRECTIVE 88-ALPHA // OBSERVER UNIT 11-GAMMA</span>
      <span><a href="./index.html">Browse Full Interactive Archive (2019–Present)</a> · <a href="/directorate">Directorate Briefings</a> · <a href="./feed.xml">Raw XML</a> · <a href="https://github.com/directive88/directive-88-alpha-v3/blob/main/LICENSE" target="_blank" rel="noopener noreferrer">MIT Licence</a></span>
    </footer>
  </main>

  <script>
    (function () {
      try {
        const raw = window.localStorage.getItem("d88_reader_prefs");
        if (raw) {
          const p = JSON.parse(raw);
          if (p.theme && ["phosphor", "amber", "slate", "violet", "dark", "manual"].includes(p.theme)) {
            document.documentElement.dataset.theme = p.theme;
          }
        }
      } catch (_) {}
      const btn = document.getElementById("copy-rss-btn");
      const urlEl = document.getElementById("rss-feed-url");
      if (btn && urlEl) {
        btn.addEventListener("click", () => {
          const url = urlEl.textContent.trim();
          if (navigator.clipboard && navigator.clipboard.writeText) {
            navigator.clipboard.writeText(url).catch(() => {});
          }
          btn.textContent = "Copied!";
          setTimeout(() => { btn.textContent = "Copy RSS URL"; }, 1600);
        });
      }
    })();
  </script>
</body>
</html>
"""


