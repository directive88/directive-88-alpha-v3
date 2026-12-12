// Privacy-first aggregate view counters for Directive 88-Alpha dossiers.
// Stores only (entry_id, UTC day, aggregate view count) in D1 — zero IPs, cookies, or PII.

const ENTRY_ID_REGEX = /^88\.[0-9A-Z]{1,4}\.\d{1,2}\.\d{1,2}(?:-(?:INT|DIG|\d{2}))?$/;
const ALLOWED_ORIGINS = new Set([
  "https://directive88.org",
  "https://www.directive88.org",
]);

let schemaReady = false;

function jsonResponse(payload, status = 200, cacheControl = "no-store") {
  return new Response(JSON.stringify(payload), {
    status,
    headers: {
      "Content-Type": "application/json; charset=utf-8",
      "Cache-Control": cacheControl,
      "X-Content-Type-Options": "nosniff",
      "Referrer-Policy": "no-referrer",
    },
  });
}

function isAllowedRequestOrigin(request) {
  const origin = request.headers.get("Origin");
  if (origin) {
    if (ALLOWED_ORIGINS.has(origin)) return true;
    try {
      const parsed = new URL(origin);
      return parsed.protocol === "https:" && parsed.hostname.endsWith(".directive-88-alpha.pages.dev");
    } catch {
      return false;
    }
  }
  const secFetchSite = request.headers.get("Sec-Fetch-Site");
  return secFetchSite === "same-origin";
}

function isPrefetchOrBot(request) {
  const purpose = (
    request.headers.get("Sec-Purpose") ||
    request.headers.get("Purpose") ||
    request.headers.get("X-Purpose") ||
    ""
  ).toLowerCase();
  if (purpose.includes("prefetch") || purpose.includes("prerender") || purpose.includes("preview")) {
    return true;
  }
  const ua = (request.headers.get("User-Agent") || "").toLowerCase();
  if (!ua) return true;
  return /bot|crawl|spider|slurp|bingpreview|headless|lighthouse|wget|curl|python-urllib|python-requests|go-http-client|facebookexternalhit|twitterbot|discordbot|slackbot|whatsapp|telegrambot|uptimerobot|pingdom/.test(
    ua
  );
}

function utcDayOffset(daysAgo = 0) {
  const d = new Date(Date.now() - daysAgo * 86400000);
  return d.toISOString().slice(0, 10);
}

async function ensureSchema(db) {
  await db.batch([
    db.prepare(
      "CREATE TABLE IF NOT EXISTS entry_views_daily (" +
        "entry_id TEXT NOT NULL, " +
        "day TEXT NOT NULL, " +
        "views INTEGER NOT NULL DEFAULT 0, " +
        "PRIMARY KEY (entry_id, day)" +
      ")"
    ),
    db.prepare("CREATE INDEX IF NOT EXISTS idx_entry_views_day ON entry_views_daily (day)"),
  ]);
  schemaReady = true;
}

function isMissingTableError(err) {
  return /no such table/i.test(String(err?.message || err || ""));
}

async function isDuplicateOrRateLimited(request, entryId) {
  // Ephemeral edge-cache deduplication: IP is never persisted to D1 or logs.
  try {
    const ip = request.headers.get("CF-Connecting-IP");
    if (!ip || typeof caches === "undefined" || !caches.default) return false;

    // 1. Deduplicate same visitor + same entry for 1 hour
    const hourBucket = Math.floor(Date.now() / 3600000);
    const dedupeKey = new Request(
      `https://views-dedupe.directive88.internal/${encodeURIComponent(ip)}/${encodeURIComponent(entryId)}/${hourBucket}`,
      { method: "GET" }
    );
    if (await caches.default.match(dedupeKey)) {
      return true;
    }

    // 2. Cap distinct view writes per IP to 25 per 10-minute window
    const rateWindow = Math.floor(Date.now() / 600000);
    const rateKey = new Request(
      `https://views-rate.directive88.internal/${encodeURIComponent(ip)}/${rateWindow}`,
      { method: "GET" }
    );
    const cachedCount = await caches.default.match(rateKey);
    const count = cachedCount ? Number(await cachedCount.text()) || 0 : 0;
    if (count >= 25) return true;

    await Promise.all([
      caches.default.put(
        dedupeKey,
        new Response("1", { headers: { "Cache-Control": "public, max-age=3600" } })
      ),
      caches.default.put(
        rateKey,
        new Response(String(count + 1), { headers: { "Cache-Control": "public, max-age=600" } })
      ),
    ]);
    return false;
  } catch {
    return false;
  }
}

async function queryWindowAggregates(db, cut7d, cut30d, cut365d) {
  const sql =
    "SELECT entry_id AS id, " +
    "SUM(CASE WHEN day >= ? THEN views ELSE 0 END) AS v7, " +
    "SUM(CASE WHEN day >= ? THEN views ELSE 0 END) AS v30, " +
    "SUM(CASE WHEN day >= ? THEN views ELSE 0 END) AS v365, " +
    "SUM(views) AS vAll " +
    "FROM entry_views_daily " +
    "GROUP BY entry_id";
  try {
    return await db.prepare(sql).bind(cut7d, cut30d, cut365d).all();
  } catch (err) {
    if (!schemaReady && isMissingTableError(err)) {
      await ensureSchema(db);
      return await db.prepare(sql).bind(cut7d, cut30d, cut365d).all();
    }
    throw err;
  }
}

function buildWindowSummary(rows, field, label) {
  let total = 0;
  const nonzero = [];
  for (const row of rows) {
    const views = Number(row[field] || 0);
    if (views > 0) {
      total += views;
      nonzero.push({ id: String(row.id || ""), views });
    }
  }
  nonzero.sort((a, b) => b.views - a.views || (b.id < a.id ? -1 : b.id > a.id ? 1 : 0));
  return { label, total_views: total, items: nonzero.slice(0, 5) };
}

export async function onRequestGet({ env }) {
  try {
    if (!env.SUBSCRIBERS_DB) {
      return jsonResponse({ ok: false, error: "Telemetry database not configured." }, 503);
    }

    // Serve from Cloudflare edge cache for 5 minutes to absorb traffic spikes cleanly
    const cacheKey = new Request("https://views-leaderboard.directive88.internal/v2/bundle", {
      method: "GET",
    });
    if (typeof caches !== "undefined" && caches.default) {
      const hit = await caches.default.match(cacheKey);
      if (hit) return hit;
    }

    const cut7d = utcDayOffset(6);    // 7 UTC days inclusive
    const cut30d = utcDayOffset(29);  // 30 UTC days inclusive
    const cut365d = utcDayOffset(364); // 365 UTC days inclusive

    const aggRes = await queryWindowAggregates(env.SUBSCRIBERS_DB, cut7d, cut30d, cut365d);
    const rows = aggRes?.results || [];

    const payload = {
      ok: true,
      updated_at: new Date().toISOString(),
      windows: {
        "7d": buildWindowSummary(rows, "v7", "7 Days"),
        "30d": buildWindowSummary(rows, "v30", "30 Days"),
        "365d": buildWindowSummary(rows, "v365", "1 Year"),
        all: buildWindowSummary(rows, "vAll", "All Time"),
      },
    };

    const resp = jsonResponse(payload, 200, "public, max-age=300, stale-while-revalidate=900");
    if (typeof caches !== "undefined" && caches.default) {
      await caches.default.put(cacheKey, resp.clone());
    }
    return resp;
  } catch (err) {
    return jsonResponse({ ok: false, error: "Unable to load access telemetry." }, 500);
  }
}

export async function onRequestPost({ request, env }) {
  try {
    if (!env.SUBSCRIBERS_DB) {
      return jsonResponse({ ok: false, error: "Telemetry database not configured." }, 503);
    }

    if (!isAllowedRequestOrigin(request)) {
      return jsonResponse({ ok: false, error: "Forbidden origin." }, 403);
    }

    if (isPrefetchOrBot(request)) {
      return jsonResponse({ ok: true, counted: false });
    }

    let body;
    try {
      body = await request.json();
    } catch {
      return jsonResponse({ ok: false, error: "Invalid JSON payload." }, 400);
    }

    const entryId = typeof body?.id === "string" ? body.id.trim() : "";
    if (!ENTRY_ID_REGEX.test(entryId)) {
      return jsonResponse({ ok: false, error: "Invalid coordinate." }, 400);
    }

    if (await isDuplicateOrRateLimited(request, entryId)) {
      return jsonResponse({ ok: true, counted: false });
    }

    const todayUtc = utcDayOffset(0);
    const upsertSql =
      "INSERT INTO entry_views_daily (entry_id, day, views) VALUES (?, ?, 1) " +
      "ON CONFLICT(entry_id, day) DO UPDATE SET views = views + 1";

    try {
      await env.SUBSCRIBERS_DB.prepare(upsertSql).bind(entryId, todayUtc).run();
    } catch (err) {
      if (!schemaReady && isMissingTableError(err)) {
        await ensureSchema(env.SUBSCRIBERS_DB);
        await env.SUBSCRIBERS_DB.prepare(upsertSql).bind(entryId, todayUtc).run();
      } else {
        throw err;
      }
    }

    return jsonResponse({ ok: true, counted: true });
  } catch (err) {
    return jsonResponse({ ok: false, error: "Unable to record view." }, 500);
  }
}
