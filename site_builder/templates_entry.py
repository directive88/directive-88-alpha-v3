"""HTML template for standalone entry SEO pages (site/entry/<id>.html)."""

ENTRY_PAGE_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en-AU">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="theme-color" content="#070b0a">
  <meta name="color-scheme" content="dark light">
  <title>{{PAGE_TITLE}}</title>
  <meta name="description" content="{{META_DESCRIPTION}}">
  <meta name="robots" content="max-image-preview:large">
  <link rel="canonical" href="{{CANONICAL_URL}}">
  <meta property="og:site_name" content="Directive 88-Alpha">
  <meta property="og:title" content="{{OG_TITLE}}">
  <meta property="og:description" content="{{META_DESCRIPTION}}">
  <meta property="og:type" content="article">
  <meta property="og:url" content="{{CANONICAL_URL}}">
  <meta property="og:image" content="{{OG_IMAGE_URL}}">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="article:published_time" content="{{PUBLISHED_ISO}}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{{OG_TITLE}}">
  <meta name="twitter:description" content="{{META_DESCRIPTION}}">
  <meta name="twitter:image" content="{{OG_IMAGE_URL}}">
  <link rel="alternate" type="application/rss+xml" title="Directive 88-Alpha Global News Feed" href="https://directive88.org/feed.xml">
  <link rel="icon" href="/favicon.ico" sizes="32x32">
  <link rel="icon" type="image/png" sizes="32x32" href="/favicon-32x32.png">
  <link rel="icon" type="image/png" sizes="48x48" href="/favicon-48x48.png">
  <link rel="icon" type="image/png" sizes="96x96" href="/favicon-96x96.png">
  <link rel="icon" type="image/svg+xml" href="/favicon.svg">
  <link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">
  <link rel="manifest" href="/site.webmanifest">
  <script type="application/ld+json">{{JSON_LD}}</script>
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
      line-height: 1.7;
      min-height: 100vh;
      padding: 2rem 1rem 4rem;
    }
    body.no-scanlines {
      background-image: radial-gradient(circle at top center, rgba(69, 230, 168, 0.045), transparent 60%);
      background-size: 100% 100%;
    }
    body.font-sans .intercept-para,
    body.font-sans h1,
    body.font-sans .related-title,
    body.font-sans .subscribe-desc {
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, Helvetica, Arial, sans-serif;
      letter-spacing: 0.005em;
    }
    body.text-large .intercept-para { font-size: 1.08rem; line-height: 1.78; }
    body.text-large h1 { font-size: clamp(1.3rem, 3vw, 1.7rem); }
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
    .skip-link:focus { left: 1rem; top: 1rem; }
    .shell { max-width: 820px; margin: 0 auto; }
    .topbar {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 0.65rem;
      margin-bottom: 1.25rem;
      padding-bottom: 0.8rem;
      border-bottom: 1px solid var(--border);
      font-size: 0.78rem;
    }
    .brand {
      display: inline-flex;
      align-items: center;
      gap: 0.5rem;
      color: var(--accent);
      text-decoration: none;
      font-weight: 700;
      letter-spacing: 0.08em;
      text-transform: uppercase;
    }
    .brand-logo {
      width: 24px;
      height: 24px;
      border-radius: 5px;
      border: 1px solid var(--border-bright);
      flex-shrink: 0;
    }
    .top-actions { display: flex; flex-wrap: wrap; gap: 0.45rem; }
    .btn {
      background: var(--surface-alt);
      color: var(--accent);
      border: 1px solid var(--border-bright);
      font-family: var(--mono);
      font-size: 0.72rem;
      padding: 0.28rem 0.65rem;
      text-decoration: none;
      cursor: pointer;
      text-transform: uppercase;
      letter-spacing: 0.04em;
    }
    .btn:hover,
    .btn:focus-visible { background: var(--accent-dim); border-color: var(--accent); outline: none; }
    .card {
      background: var(--surface);
      border: 1px solid var(--border-bright);
      border-top: 3px solid var(--accent);
      padding: 1.65rem 1.85rem;
      box-shadow: 0 12px 32px rgba(0, 0, 0, 0.45);
    }
    .card.kind-internal_log { border-top-color: var(--inference); }
    .card.kind-daily_digest { border-top-color: var(--cyan); }
    .card.kind-protocol { border-top-color: var(--cyan); }
    .meta {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 0.5rem;
      padding-bottom: 0.8rem;
      margin-bottom: 1rem;
      border-bottom: 1px dashed var(--border);
      font-size: 0.78rem;
    }
    .meta-left { display: flex; flex-wrap: wrap; align-items: center; gap: 0.45rem; }
    .log-id {
      background: var(--accent-dim);
      color: var(--accent);
      border: 1px solid var(--border-bright);
      padding: 0.14rem 0.5rem;
      font-weight: 700;
    }
    .kind-internal_log .log-id {
      background: var(--inference-bg);
      color: var(--inference);
      border-color: rgba(242, 193, 78, 0.4);
    }
    .kind-daily_digest .log-id,
    .kind-protocol .log-id {
      background: var(--cyan-dim);
      color: var(--cyan);
      border-color: rgba(95, 215, 230, 0.4);
    }
    .badge {
      font-size: 0.68rem;
      text-transform: uppercase;
      letter-spacing: 0.07em;
      padding: 0.14rem 0.44rem;
      border: 1px solid var(--border);
      color: var(--text-muted);
    }
    .status-pill {
      font-size: 0.7rem;
      color: var(--inference);
      background: var(--inference-bg);
      border: 1px solid rgba(242, 193, 78, 0.35);
      padding: 0.12rem 0.45rem;
    }
    .log-time { color: var(--text-muted); }
    .context { font-size: 0.78rem; color: var(--text-muted); margin-bottom: 0.6rem; }
    h1 {
      font-size: clamp(1.2rem, 2.8vw, 1.55rem);
      line-height: 1.35;
      color: var(--heading);
      margin-bottom: 1.1rem;
    }
    .intercept-para { font-size: 0.96rem; margin-bottom: 1rem; color: var(--text); }
    .inference-para {
      background: rgba(242, 193, 78, 0.055);
      border-left: 2px solid var(--inference);
      padding: 0.8rem 1rem;
    }
    .inference-tag {
      color: var(--inference);
      background: var(--inference-bg);
      padding: 0.02rem 0.35rem;
      font-weight: 700;
      font-size: 0.88em;
    }
    .signals-block {
      margin-top: 1.1rem;
      padding-top: 0.9rem;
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
    .signals-list {
      list-style: none;
      display: flex;
      flex-direction: column;
      gap: 0.32rem;
      font-size: 0.82rem;
    }
    .signals-list a { color: var(--link); text-decoration: none; overflow-wrap: break-word; }
    .signals-list a:hover { text-decoration: underline; }
    .sig-outlet { color: var(--text); font-weight: 600; }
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
    .tags { display: flex; flex-wrap: wrap; gap: 0.4rem; margin-top: 1rem; }
    .topic-badge {
      font-size: 0.7rem;
      color: var(--accent);
      background: var(--accent-dim);
      border: 1px solid var(--border-bright);
      padding: 0.12rem 0.45rem;
      text-decoration: none;
    }
    .share-row {
      display: flex;
      flex-wrap: wrap;
      gap: 0.5rem;
      margin-top: 1.2rem;
      padding-top: 1rem;
      border-top: 1px dashed var(--border);
    }
    .subscribe-box {
      margin-top: 1.25rem;
      background: var(--surface);
      border: 1px solid var(--border-bright);
      border-left: 3px solid var(--accent);
      padding: 1rem 1.2rem;
    }
    .subscribe-head {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 0.4rem;
      margin-bottom: 0.4rem;
    }
    .subscribe-kicker {
      font-size: 0.72rem;
      text-transform: uppercase;
      letter-spacing: 0.1em;
      color: var(--accent);
      font-weight: 700;
    }
    .subscribe-note { font-size: 0.71rem; color: var(--text-muted); }
    .subscribe-desc { font-size: 0.8rem; color: var(--text); margin-bottom: 0.7rem; }
    .subscribe-form { display: flex; flex-wrap: wrap; gap: 0.5rem; align-items: center; }
    .subscribe-hp { position: absolute; left: -9999px; width: 1px; height: 1px; opacity: 0; pointer-events: none; }
    .subscribe-input {
      flex: 1 1 220px;
      background: var(--bg);
      color: var(--text);
      border: 1px solid var(--border-bright);
      font-family: var(--mono);
      font-size: 0.8rem;
      padding: 0.48rem 0.7rem;
    }
    .subscribe-input:focus { outline: none; border-color: var(--accent); }
    .subscribe-submit {
      background: var(--accent-dim);
      color: var(--accent);
      border: 1px solid var(--accent);
      font-family: var(--mono);
      font-size: 0.74rem;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.06em;
      padding: 0.5rem 0.9rem;
      cursor: pointer;
    }
    .subscribe-submit:hover { background: rgba(69, 230, 168, 0.22); }
    .subscribe-submit:disabled { opacity: 0.55; cursor: wait; }
    .subscribe-status { margin-top: 0.45rem; font-size: 0.74rem; min-height: 1.1em; color: var(--text-muted); }
    .subscribe-status.ok { color: var(--accent); }
    .subscribe-status.err { color: var(--inference); }
    .related-panel {
      margin-top: 1.25rem;
      background: var(--surface);
      border: 1px solid var(--border);
      padding: 1rem 1.2rem;
    }
    .related-heading {
      font-size: 0.72rem;
      text-transform: uppercase;
      letter-spacing: 0.1em;
      color: var(--cyan);
      font-weight: 700;
      margin-bottom: 0.65rem;
    }
    .related-list {
      list-style: none;
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
      gap: 0.65rem;
    }
    .related-list a {
      display: flex;
      flex-direction: column;
      gap: 0.25rem;
      height: 100%;
      background: var(--surface-alt);
      border: 1px solid var(--border);
      padding: 0.65rem 0.8rem;
      text-decoration: none;
      color: var(--text);
      font-size: 0.78rem;
    }
    .related-list a:hover { border-color: var(--cyan); }
    .related-meta { font-size: 0.69rem; color: var(--text-muted); }
    .related-code { color: var(--accent); font-weight: 700; }
    .related-title { color: var(--heading); line-height: 1.38; }
    .pager {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 0.75rem;
      margin-top: 1.25rem;
    }
    .pager a {
      background: var(--surface);
      border: 1px solid var(--border);
      padding: 0.75rem 0.9rem;
      text-decoration: none;
      color: var(--text);
      font-size: 0.78rem;
      display: flex;
      flex-direction: column;
      gap: 0.25rem;
    }
    .pager a:hover { border-color: var(--accent); }
    .pager .pager-dir { font-size: 0.68rem; color: var(--accent); text-transform: uppercase; letter-spacing: 0.08em; }
    .pager .pager-next { text-align: right; }
    .footer {
      margin-top: 2rem;
      padding-top: 0.9rem;
      border-top: 1px solid var(--border);
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      gap: 0.5rem;
      font-size: 0.75rem;
      color: var(--text-muted);
    }
    .footer a { color: var(--accent); text-decoration: none; }
    .cadence-group { display: flex; flex-wrap: wrap; gap: 0.4rem; margin-bottom: 0.65rem; }
    .cadence-btn {
      flex: 1 1 92px;
      min-height: 40px;
      padding: 0.38rem 0.55rem;
      border-radius: 5px;
      border: 1px solid var(--border-bright);
      background: var(--inset);
      color: var(--text-muted);
      font-family: var(--mono);
      font-size: 0.72rem;
      font-weight: 700;
      cursor: pointer;
    }
    .cadence-btn.active { border-color: var(--accent); background: var(--accent-dim); color: var(--accent); }
    @media (max-width: 640px) {
      body { padding: 0.9rem 0.65rem 2.5rem; }
      .card { padding: 1.1rem 0.95rem; }
      .intercept-para { font-size: 0.98rem; line-height: 1.7; }
      .btn, .subscribe-submit, .cadence-btn { min-height: 44px; }
      .pager { grid-template-columns: 1fr; }
      .pager .pager-next { text-align: left; }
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
    @media print {
      body { background: #fff !important; color: #111 !important; padding: 0; }
      .topbar, .share-row, .subscribe-box, .related-panel, .pager, .skip-link { display: none !important; }
      .card { border: 1px solid #999; box-shadow: none; background: #fff; color: #111; }
      h1, .intercept-para, .sig-outlet { color: #111 !important; }
      .inference-para { background: #f5f5f5; border-left-color: #333; }
      .inference-tag, .log-id { color: #111; background: #eee; border-color: #999; }
      a { color: #111 !important; }
    }
  </style>
</head>
<body class="font-sans no-scanlines">
  <a class="skip-link" href="#entry-content">Skip to dossier</a>
  <main class="shell">
    <nav class="topbar" aria-label="Archive navigation">
      <a class="brand" href="../"><svg class="brand-logo" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="24" height="24" aria-hidden="true" style="background:#070b0a;display:block;forced-color-adjust:none;"><rect width="64" height="64" rx="12" fill="#070b0a"/><circle cx="32" cy="32" r="20" fill="none" stroke="#45e6a8" stroke-width="3"/><circle cx="32" cy="32" r="3" fill="#45e6a8"/><ellipse cx="32" cy="32" rx="30" ry="10.5" fill="none" stroke="#5fd7e6" stroke-width="2.6" transform="rotate(-42 32 32)"/><circle cx="53.5" cy="12.5" r="5" fill="#f2c14e"/></svg><span>DIRECTIVE 88-ALPHA // SOL-3 ARCHIVE</span></a>
      <div class="top-actions">
        <a class="btn" href="../?entry={{ENTRY_ID_ENC}}">Open in Archive</a>
        <a class="btn" href="/directorate">Directorate</a>
        <a class="btn" href="/rss">RSS Feed</a>
        <a class="btn" href="../">Latest 24h</a>
      </div>
    </nav>

    <article id="entry-content" class="card hud-frame kind-{{ENTRY_KIND}}">
      <header class="meta">
        <div class="meta-left">
          <span class="log-id">{{ENTRY_ID}}</span>
          <span class="badge">{{KIND_LABEL}}</span>
          {{STATUS_HTML}}
        </div>
        <time class="log-time" datetime="{{ENTRY_DATE}}">{{DATE_RANGE}}</time>
      </header>
      <div class="context">{{CONTEXT_LINE}}</div>
      <h1>{{ENTRY_TITLE}}</h1>
      <div class="body">
        {{BODY_HTML}}
        {{SIGNALS_HTML}}
      </div>
      {{TOPICS_HTML}}
      <div class="share-row">
        <button type="button" id="copy-link-btn" class="btn">Share / Copy Link</button>
        <button type="button" id="copy-quote-btn" class="btn">Copy Quote</button>
        <button type="button" id="download-card-btn" class="btn">Card PNG</button>
        <a class="btn" href="../?epoch={{EPOCH_KEY_ENC}}">Browse {{EPOCH_LABEL}}</a>
        <a class="btn" href="https://github.com/directive88/directive-88-alpha-v3/issues/new?title=Factual+Correction+Report+%5B{{ENTRY_ID_ENC}}%5D&amp;body=Entry+ID%3A+{{ENTRY_ID_ENC}}%0AIssue+observed%3A+%0ASource+link%3A+" target="_blank" rel="noopener noreferrer">Report Error</a>
      </div>
    </article>

    <section class="subscribe-box" aria-label="Email Briefings Signup">
      <div class="subscribe-head">
        <span class="subscribe-kicker">Email Briefings</span>
        <span class="subscribe-note">Free · Zero Trackers · 1-Click Unsubscribe</span>
      </div>
      <p class="subscribe-desc">Get verified global news and detached <strong>[Inference]</strong> in your inbox. Choose a Sunday weekly synthesis, a daily evening digest, or both.</p>
      <div class="cadence-group" role="radiogroup" aria-label="Email briefing cadence">
        <button type="button" class="cadence-btn active" data-cadence="weekly" role="radio" aria-checked="true">Weekly (Sun 18:00 UTC)</button>
        <button type="button" class="cadence-btn" data-cadence="daily" role="radio" aria-checked="false">Daily (22:00 UTC)</button>
        <button type="button" class="cadence-btn" data-cadence="both" role="radio" aria-checked="false">Both</button>
      </div>
      <form id="entry-subscribe-form" class="subscribe-form" novalidate>
        <input type="text" name="website" id="entry-subscribe-hp" class="subscribe-hp" tabindex="-1" autocomplete="off" aria-hidden="true">
        <input type="hidden" name="cadence" id="entry-subscribe-cadence" value="weekly">
        <input type="email" id="entry-subscribe-email" class="subscribe-input" placeholder="you@domain.com" required autocomplete="email" aria-label="Email address for Directive 88-Alpha briefings">
        <button type="submit" id="entry-subscribe-submit" class="subscribe-submit">Subscribe Free</button>
        <div id="entry-turnstile-slot" class="turnstile-slot" style="flex-basis:100%;"></div>
      </form>
      <div id="entry-subscribe-status" class="subscribe-status" aria-live="polite"></div>
    </section>

    {{RELATED_HTML}}

    <nav class="pager" aria-label="Adjacent archive records">
      {{PREV_LINK}}
      {{NEXT_LINK}}
    </nav>

    <footer class="footer">
      <span>&copy; {{MAX_YEAR}} DIRECTIVE 88-ALPHA // OBSERVER UNIT 11-GAMMA</span>
      <span><a href="../">Full Archive (2019–Present)</a> · <a href="/directorate">Directorate Briefings</a> · <a href="/rss">RSS 2.0</a> · <a href="https://github.com/directive88/directive-88-alpha-v3/blob/main/LICENSE" target="_blank" rel="noopener noreferrer">MIT Licence</a></span>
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
          document.body.classList.toggle("text-large", p.size === "large");
          document.body.classList.toggle("font-sans", p.font !== "mono");
          document.body.classList.toggle("no-scanlines", p.scan !== "on" || p.theme === "manual");
        }
      } catch (_) {}

      const linkBtn = document.getElementById("copy-link-btn");
      const quoteBtn = document.getElementById("copy-quote-btn");
      const cardBtn = document.getElementById("download-card-btn");
      const canonical = {{CANONICAL_JSON}};
      const quoteText = {{QUOTE_JSON}};
      const cardData = {{CARD_DATA_JSON}};

      function copyStr(val, btn, label) {
        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(val).catch(() => {});
        }
        const orig = btn.textContent;
        btn.textContent = label;
        setTimeout(() => { btn.textContent = orig; }, 1400);
      }

      function wrapLines(ctx, text, maxWidth, maxLines) {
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

      function downloadCardPng(entry) {
        const W = 1200, H = 675, pad = 44;
        const canvas = document.createElement("canvas");
        canvas.width = W; canvas.height = H;
        const ctx = canvas.getContext("2d");
        if (!ctx) return;
        const isInternal = entry.kind === "internal_log";
        const accent = isInternal ? "#f2c14e" : "#45e6a8";
        ctx.fillStyle = "#070b0a";
        ctx.fillRect(0, 0, W, H);
        ctx.strokeStyle = "rgba(69, 230, 168, 0.06)";
        ctx.lineWidth = 1;
        for (let x = 0; x < W; x += 40) { ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, H); ctx.stroke(); }
        for (let y = 0; y < H; y += 40) { ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke(); }
        ctx.fillStyle = "#0c1412";
        ctx.fillRect(pad, pad, W - pad * 2, H - pad * 2);
        ctx.strokeStyle = isInternal ? "rgba(242, 193, 78, 0.55)" : "#2e6052";
        ctx.lineWidth = 2;
        ctx.strokeRect(pad, pad, W - pad * 2, H - pad * 2);
        ctx.fillStyle = accent;
        ctx.fillRect(pad, pad, W - pad * 2, 5);
        const mono = '"Cascadia Code", "JetBrains Mono", Consolas, monospace';
        const innerX = pad + 42, innerW = W - (pad + 42) * 2;
        ctx.fillStyle = accent;
        ctx.beginPath(); ctx.arc(innerX + 6, pad + 44, 6, 0, Math.PI * 2); ctx.fill();
        ctx.font = `700 18px ${mono}`;
        ctx.fillText(isInternal ? "DIRECTIVE 88-ALPHA // OBSERVER INTERNAL LOG" : "DIRECTIVE 88-ALPHA // ORBITAL INTERCEPT", innerX + 22, pad + 50);
        ctx.font = `600 18px ${mono}`;
        ctx.fillStyle = "#84a498";
        const dStr = String(entry.date_range || "");
        ctx.fillText(dStr, W - pad - 42 - ctx.measureText(dStr).width, pad + 50);
        const idText = `[${entry.id}]`;
        ctx.font = `700 20px ${mono}`;
        const idW = ctx.measureText(idText).width + 22;
        ctx.fillStyle = isInternal ? "rgba(242, 193, 78, 0.14)" : "rgba(69, 230, 168, 0.14)";
        ctx.fillRect(innerX, pad + 72, idW, 34);
        ctx.strokeStyle = accent; ctx.lineWidth = 1;
        ctx.strokeRect(innerX, pad + 72, idW, 34);
        ctx.fillStyle = accent;
        ctx.fillText(idText, innerX + 11, pad + 96);
        ctx.font = `700 30px ${mono}`;
        ctx.fillStyle = "#f0faf6";
        let y = pad + 150;
        for (const ln of wrapLines(ctx, entry.title, innerW, 2)) { ctx.fillText(ln, innerX, y); y += 38; }
        const paras = String(entry.body || "").split(/\n\s*\n/).map((p) => p.trim()).filter(Boolean);
        const factPara = paras.find((p) => !p.startsWith("[Inference]")) || "";
        const infPara = paras.find((p) => p.startsWith("[Inference]")) || (paras.length > 1 ? paras[1] : "");
        y += 10;
        if (factPara) {
          ctx.font = `400 20px ${mono}`;
          ctx.fillStyle = "#d7e7e0";
          for (const ln of wrapLines(ctx, factPara, innerW, infPara ? 4 : 7)) { ctx.fillText(ln, innerX, y); y += 30; }
          y += 14;
        }
        if (infPara && y < H - pad - 120) {
          ctx.font = `400 19px ${mono}`;
          const maxInf = Math.max(2, Math.floor((H - pad - 105 - y) / 28));
          const infLines = wrapLines(ctx, infPara, innerW - 34, Math.min(4, maxInf));
          const boxH = infLines.length * 28 + 26;
          ctx.fillStyle = "rgba(242, 193, 78, 0.08)";
          ctx.fillRect(innerX, y - 20, innerW, boxH);
          ctx.fillStyle = "#f2c14e";
          ctx.fillRect(innerX, y - 20, 4, boxH);
          ctx.fillStyle = "#f4e6c2";
          let iy = y + 8;
          for (const ln of infLines) { ctx.fillText(ln, innerX + 20, iy); iy += 28; }
        }
        const footY = H - pad - 30;
        ctx.strokeStyle = "#1e3a32"; ctx.lineWidth = 1;
        ctx.beginPath(); ctx.moveTo(innerX, footY - 26); ctx.lineTo(W - pad - 42, footY - 26); ctx.stroke();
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

      if (linkBtn) linkBtn.addEventListener("click", async () => {
        if (navigator.share) {
          try {
            await navigator.share({
              title: `${cardData.title} · Directive 88-Alpha`,
              text: `[${cardData.id}] ${cardData.title}`,
              url: canonical,
            });
            return;
          } catch (err) {
            if (err && err.name === "AbortError") return;
          }
        }
        copyStr(canonical, linkBtn, "Copied!");
      });
      if (quoteBtn) quoteBtn.addEventListener("click", () => copyStr(quoteText, quoteBtn, "Quoted!"));
      if (cardBtn) cardBtn.addEventListener("click", () => {
        downloadCardPng(cardData);
        const orig = cardBtn.textContent;
        cardBtn.textContent = "Saved!";
        setTimeout(() => { cardBtn.textContent = orig; }, 1400);
      });

      try {
        const eid = cardData && cardData.id;
        if (eid && !navigator.webdriver && document.visibilityState !== "prerender" && window.location.protocol.startsWith("http")) {
          const sk = "d88_v_" + eid;
          if (!window.sessionStorage.getItem(sk)) {
            window.setTimeout(() => {
              try {
                if (document.visibilityState !== "visible" || window.sessionStorage.getItem(sk)) return;
                window.sessionStorage.setItem(sk, "1");
                fetch("/api/views", {
                  method: "POST",
                  headers: { "Content-Type": "application/json" },
                  body: JSON.stringify({ id: eid }),
                  keepalive: true,
                }).catch(() => {});
              } catch (_) {}
            }, 1500);
          }
        }
      } catch (_) {}

      const subForm = document.getElementById("entry-subscribe-form");
      const subEmail = document.getElementById("entry-subscribe-email");
      const subHp = document.getElementById("entry-subscribe-hp");
      const subCadence = document.getElementById("entry-subscribe-cadence");
      const subBtn = document.getElementById("entry-subscribe-submit");
      const subStatus = document.getElementById("entry-subscribe-status");
      const subTsSlot = document.getElementById("entry-turnstile-slot");
      const TURNSTILE_SITEKEY = "0x4AAAAAAG3I7USRee23uxYV";
      let entryTsWidgetId = null;
      let entryTsToken = "";

      function renderEntryTurnstile() {
        if (!subTsSlot || entryTsWidgetId !== null || typeof window.turnstile === "undefined") return;
        const isLight = document.documentElement.getAttribute("data-theme") === "manual";
        entryTsWidgetId = window.turnstile.render(subTsSlot, {
          sitekey: TURNSTILE_SITEKEY,
          action: "subscribe",
          theme: isLight ? "light" : "dark",
          appearance: "interaction-only",
          size: "flexible",
          callback: (token) => { entryTsToken = token || ""; },
          "expired-callback": () => { entryTsToken = ""; },
          "error-callback": () => { entryTsToken = ""; },
        });
      }
      window.onD88TurnstileLoad = renderEntryTurnstile;
      if (typeof window.turnstile !== "undefined") renderEntryTurnstile();

      document.querySelectorAll(".cadence-btn").forEach((btn) => {
        btn.addEventListener("click", () => {
          const chosen = btn.dataset.cadence || "weekly";
          if (subCadence) subCadence.value = chosen;
          document.querySelectorAll(".cadence-btn").forEach((other) => {
            const active = other === btn;
            other.classList.toggle("active", active);
            other.setAttribute("aria-checked", String(active));
          });
        });
      });
      if (subForm && subEmail && subBtn && subStatus) {
        subForm.addEventListener("submit", async (ev) => {
          ev.preventDefault();
          const email = subEmail.value.trim();
          const cadence = (subCadence && subCadence.value) || "weekly";
          if (!email || !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email)) {
            subStatus.className = "subscribe-status err";
            subStatus.textContent = "Please enter a valid email address.";
            return;
          }
          if (entryTsWidgetId === null && typeof window.turnstile !== "undefined") renderEntryTurnstile();
          const liveToken =
            entryTsToken ||
            (entryTsWidgetId !== null && typeof window.turnstile !== "undefined"
              ? window.turnstile.getResponse(entryTsWidgetId) || ""
              : "");
          if (!liveToken) {
            subStatus.className = "subscribe-status err";
            subStatus.textContent = "Completing human verification. Please click Subscribe again in a moment.";
            return;
          }
          subBtn.disabled = true;
          subBtn.textContent = "Sending link...";
          subStatus.className = "subscribe-status";
          subStatus.textContent = "Sending confirmation link...";
          try {
            const resp = await fetch("/api/subscribe", {
              method: "POST",
              headers: { "Content-Type": "application/json" },
              body: JSON.stringify({
                email,
                cadence,
                website: subHp ? subHp.value : "",
                source: "entry",
                "cf-turnstile-response": liveToken,
              }),
            });
            const data = await resp.json().catch(() => ({}));
            if (resp.ok && data.ok) {
              subStatus.className = "subscribe-status ok";
              subStatus.textContent = data.message || "Check your inbox to confirm your briefing subscription.";
              subEmail.value = "";
            } else {
              subStatus.className = "subscribe-status err";
              subStatus.textContent = data.error || "Could not subscribe right now. Please try again.";
            }
          } catch (_) {
            subStatus.className = "subscribe-status err";
            subStatus.textContent = "Service temporarily unreachable. Please try again shortly.";
          } finally {
            entryTsToken = "";
            if (entryTsWidgetId !== null && typeof window.turnstile !== "undefined") {
              try { window.turnstile.reset(entryTsWidgetId); } catch (_) {}
            }
            subBtn.disabled = false;
            subBtn.textContent = "Subscribe Free";
          }
        });
      }
    })();
  </script>
  <script src="https://challenges.cloudflare.com/turnstile/v0/api.js?onload=onD88TurnstileLoad&render=explicit" async defer></script>
</body>
</html>
"""


