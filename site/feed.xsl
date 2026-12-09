<?xml version="1.0" encoding="UTF-8"?>
<xsl:stylesheet version="1.0"
  xmlns:xsl="http://www.w3.org/1999/XSL/Transform"
  xmlns:d88="https://directive-88-alpha-v3.pages.dev/ns"
  exclude-result-prefixes="d88">
  <xsl:output method="html" version="1.0" encoding="UTF-8" indent="yes"/>

  <xsl:template match="/">
    <html lang="en-AU">
      <head>
        <meta charset="utf-8"/>
        <meta name="viewport" content="width=device-width, initial-scale=1.0"/>
        <title><xsl:value-of select="/rss/channel/title"/> // RSS FEED</title>
        <style>
          :root {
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
            width: 8px; height: 8px; border-radius: 50%;
            background: var(--accent); box-shadow: 0 0 8px var(--accent);
            display: inline-block;
          }
          .util-bar { display: flex; flex-wrap: wrap; gap: 0.5rem; align-items: center; }
          .util-btn {
            background: var(--surface-alt);
            color: var(--accent);
            border: 1px solid var(--border-bright);
            font-family: var(--mono);
            font-size: 0.72rem;
            padding: 0.25rem 0.65rem;
            text-decoration: none;
            cursor: pointer;
            letter-spacing: 0.05em;
            text-transform: uppercase;
          }
          .util-btn:hover { background: var(--accent-dim); border-color: var(--accent); }
          .station-title {
            font-size: clamp(1.35rem, 3vw, 1.9rem);
            font-weight: 700;
            letter-spacing: 0.06em;
            color: #f0faf6;
            margin-bottom: 0.35rem;
          }
          .station-subtitle { font-size: 0.88rem; color: var(--text-muted); margin-bottom: 1rem; }
          .rss-subscribe-box {
            background: var(--surface-alt);
            border: 1px solid var(--border);
            padding: 0.75rem 1rem;
            font-size: 0.8rem;
            color: var(--text-muted);
            display: flex;
            flex-wrap: wrap;
            justify-content: space-between;
            align-items: center;
            gap: 0.6rem;
          }
          .rss-subscribe-box code {
            color: var(--accent);
            background: #060a09;
            padding: 0.2rem 0.45rem;
            border: 1px solid var(--border);
            word-break: break-all;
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
          .card-title { font-size: 0.98rem; font-weight: 700; margin-bottom: 0.65rem; }
          .card-title a { color: #f0faf6; text-decoration: none; }
          .card-title a:hover { color: var(--accent); text-decoration: underline; }
          .intercept-para { font-size: 0.92rem; margin-bottom: 0.85rem; color: var(--text); }
          .intercept-para:last-child { margin-bottom: 0; }
          .inference-para {
            background: rgba(242, 193, 78, 0.045);
            border-left: 2px solid var(--inference);
            padding: 0.65rem 0.85rem;
          }
          .signals-block {
            margin-top: 0.95rem;
            padding-top: 0.8rem;
            border-top: 1px solid var(--border);
          }
          .signals-heading {
            font-size: 0.72rem;
            letter-spacing: 0.1em;
            color: var(--accent);
            margin-bottom: 0.4rem;
            font-weight: 700;
          }
          .signals-list {
            list-style: none;
            display: flex;
            flex-direction: column;
            gap: 0.3rem;
            font-size: 0.8rem;
          }
          .signals-list li { color: var(--text-muted); word-break: break-word; }
          .sig-outlet { color: var(--text); font-weight: 600; }
          .signals-list a { color: var(--link); text-decoration: none; }
          .signals-list a:hover { text-decoration: underline; }
          .card-tags { display: flex; flex-wrap: wrap; gap: 0.35rem; margin-top: 0.85rem; }
          .topic-badge {
            font-size: 0.68rem;
            color: var(--accent);
            background: rgba(69, 230, 168, 0.08);
            border: 1px solid rgba(69, 230, 168, 0.3);
            padding: 0.1rem 0.42rem;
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
        </style>
      </head>
      <body>
        <main class="terminal-shell">
          <header class="station-header">
            <div class="status-bar">
              <span class="status-indicator"><span class="pulse-dot"></span>RSS 2.0 TELEMETRY UPLINK // SOL-3 HIGH ORBIT</span>
              <div class="util-bar">
                <a class="util-btn" href="/">Return to Full Archive</a>
              </div>
            </div>
            <h1 class="station-title">DIRECTIVE 88-ALPHA // RSS FEED</h1>
            <p class="station-subtitle"><xsl:value-of select="/rss/channel/description"/></p>
            <div class="rss-subscribe-box">
              <span>Subscribe in any RSS reader using this URL: <code>https://directive-88-alpha-v3.pages.dev/feed.xml</code></span>
              <span>Updated: <xsl:value-of select="/rss/channel/lastBuildDate"/></span>
            </div>
          </header>

          <div class="feed-section-header">
            <span>Latest <strong><xsl:value-of select="count(/rss/channel/item)"/></strong> Broadcast Intercepts</span>
            <span>Protocol: Grounded + Causal Inference</span>
          </div>

          <section class="intercept-feed">
            <xsl:for-each select="/rss/channel/item">
              <article>
                <xsl:attribute name="class">
                  <xsl:text>intercept-card kind-</xsl:text>
                  <xsl:value-of select="d88:kind"/>
                </xsl:attribute>
                <header class="card-meta">
                  <div class="meta-left">
                    <a class="log-id">
                      <xsl:attribute name="href"><xsl:value-of select="link"/></xsl:attribute>
                      <xsl:value-of select="d88:id"/>
                    </a>
                    <span class="kind-badge"><xsl:value-of select="d88:kindLabel"/></span>
                    <xsl:if test="string-length(d88:status) &gt; 0">
                      <span class="status-pill">Status: <xsl:value-of select="d88:status"/></span>
                    </xsl:if>
                  </div>
                  <time class="log-time"><xsl:value-of select="d88:dateRange"/></time>
                </header>
                <div class="card-context"><xsl:value-of select="d88:context"/></div>
                <h2 class="card-title">
                  <a>
                    <xsl:attribute name="href"><xsl:value-of select="link"/></xsl:attribute>
                    <xsl:value-of select="d88:headline"/>
                  </a>
                </h2>
                <div class="card-body">
                  <xsl:for-each select="d88:paragraph">
                    <p>
                      <xsl:attribute name="class">
                        <xsl:choose>
                          <xsl:when test="@type = 'inference'">intercept-para inference-para</xsl:when>
                          <xsl:otherwise>intercept-para</xsl:otherwise>
                        </xsl:choose>
                      </xsl:attribute>
                      <xsl:value-of select="."/>
                    </p>
                  </xsl:for-each>
                  <xsl:if test="count(d88:signal) &gt; 0">
                    <div class="signals-block">
                      <div class="signals-heading">VERIFIED SIGNALS</div>
                      <ul class="signals-list">
                        <xsl:for-each select="d88:signal">
                          <li>
                            <span class="sig-outlet"><xsl:value-of select="@outlet"/></span>
                            <xsl:if test="string-length(@url) &gt; 0">
                              <xsl:text>: </xsl:text>
                              <a target="_blank" rel="noopener noreferrer">
                                <xsl:attribute name="href"><xsl:value-of select="@url"/></xsl:attribute>
                                <xsl:value-of select="@url"/>
                              </a>
                            </xsl:if>
                          </li>
                        </xsl:for-each>
                      </ul>
                    </div>
                  </xsl:if>
                </div>
                <xsl:if test="count(category) &gt; 0">
                  <div class="card-tags">
                    <xsl:for-each select="category">
                      <span class="topic-badge"><xsl:value-of select="."/></span>
                    </xsl:for-each>
                  </div>
                </xsl:if>
              </article>
            </xsl:for-each>
          </section>

          <footer class="station-footer">
            <span>DIRECTIVE 88-ALPHA // OBSERVER UNIT 11-GAMMA</span>
            <span><a href="/">Browse Full Interactive Archive (2019–Present)</a></span>
          </footer>
        </main>
      </body>
    </html>
  </xsl:template>
</xsl:stylesheet>
