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
  if (schemaReady) return;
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

    // 2. Cap distinct view writes per IP to 40 per 10-minute window
    const rateWindow = Math.floor(Date.now() / 600000);
    const rateKey = new Request(
      `https://views-rate.directive88.internal/${encodeURIComponent(ip)}/${rateWindow}`,
      { method: "GET" }
    );
    const cachedCount = await caches.default.match(rateKey);
    const count = cachedCount ? Number(await cachedCount.text()) || 0 : 0;
    if (count >= 40) return true;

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

export async function onRequestGet({ env }) {
  try {
    if (!env.SUBSCRIBERS_DB) {
      return jsonResponse({ ok: false, error: "Telemetry database not configured." }, 503);
    }

    // Serve from Cloudflare edge cache for 3 minutes to absorb traffic spikes cleanly
    const cacheKey = new Request("https://views-leaderboard.directive88.internal/v1/bundle", {
      method: "GET",
    });
    if (typeof caches !== "undefined" && caches.default) {
      const hit = await caches.default.match(cacheKey);
      if (hit) return hit;
    }

    await ensureSchema(env.SUBSCRIBERS_DB);

    const cut7d = utcDayOffset(6);    // 7 UTC days inclusive
    const cut30d = utcDayOffset(29);  // 30 UTC days inclusive
    const cut365d = utcDayOffset(364); // 365 UTC days inclusive

    const topSinceSql =
      "SELECT entry_id AS id, SUM(views) AS views " +
      "FROM entry_views_daily " +
      "WHERE day >= ? " +
      "GROUP BY entry_id " +
      "ORDER BY views DESC, entry_id DESC " +
      "LIMIT 5";

    const topAllSql =
      "SELECT entry_id AS id, SUM(views) AS views " +
      "FROM entry_views_daily " +
      "GROUP BY entry_id " +
      "ORDER BY views DESC, entry_id DESC " +
      "LIMIT 5";

    const totalSinceSql =
      "SELECT COALESCE(SUM(views), 0) AS total FROM entry_views_daily WHERE day >= ?";
    const totalAllSql =
      "SELECT COALESCE(SUM(views), 0) AS total FROM entry_views_daily";

    const [r7, r30, r365, rAll, t7, t30, t365, tAll] = await env.SUBSCRIBERS_DB.batch([
      env.SUBSCRIBERS_DB.prepare(topSinceSql).bind(cut7d),
      env.SUBSCRIBERS_DB.prepare(topSinceSql).bind(cut30d),
      env.SUBSCRIBERS_DB.prepare(topSinceSql).bind(cut365d),
      env.SUBSCRIBERS_DB.prepare(topAllSql),
      env.SUBSCRIBERS_DB.prepare(totalSinceSql).bind(cut7d),
      env.SUBSCRIBERS_DB.prepare(totalSinceSql).bind(cut30d),
      env.SUBSCRIBERS_DB.prepare(totalSinceSql).bind(cut365d),
      env.SUBSCRIBERS_DB.prepare(totalAllSql),
    ]);

    const normaliseRows = (res) =>
      (res?.results || []).map((row) => ({
        id: String(row.id || ""),
        views: Number(row.views || 0),
      }));

    const readTotal = (res) => Number(res?.results?.[0]?.total || 0);

    const payload = {
      ok: true,
      updated_at: new Date().toISOString(),
      windows: {
        "7d": { label: "7 Days", total_views: readTotal(t7), items: normaliseRows(r7) },
        "30d": { label: "30 Days", total_views: readTotal(t30), items: normaliseRows(r30) },
        "365d": { label: "1 Year", total_views: readTotal(t365), items: normaliseRows(r365) },
        all: { label: "All Time", total_views: readTotal(tAll), items: normaliseRows(rAll) },
      },
    };

    const resp = jsonResponse(payload, 200, "public, max-age=180, stale-while-revalidate=600");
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

    await ensureSchema(env.SUBSCRIBERS_DB);
    const todayUtc = utcDayOffset(0);

    await env.SUBSCRIBERS_DB.prepare(
      "INSERT INTO entry_views_daily (entry_id, day, views) VALUES (?, ?, 1) " +
        "ON CONFLICT(entry_id, day) DO UPDATE SET views = views + 1"
    )
      .bind(entryId, todayUtc)
      .run();

    return jsonResponse({ ok: true, counted: true });
  } catch (err) {
    return jsonResponse({ ok: false, error: "Unable to record view." }, 500);
  }
}
