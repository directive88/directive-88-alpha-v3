const EMAIL_REGEX = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;
const SITE_URL = "https://directive88.org";

function jsonResponse(payload, status = 200) {
  return new Response(JSON.stringify(payload), {
    status,
    headers: {
      "Content-Type": "application/json; charset=utf-8",
      "Cache-Control": "no-store",
    },
  });
}

function generateToken() {
  const bytes = new Uint8Array(16);
  crypto.getRandomValues(bytes);
  return Array.from(bytes, (b) => b.toString(16).padStart(2, "0")).join("");
}

async function sendWelcomeEmail(env, toEmail, token) {
  const apiKey = env.RESEND_API_KEY;
  if (!apiKey) return { sent: false, reason: "RESEND_API_KEY not configured" };

  const fromAddress = env.EMAIL_FROM || "Observer Unit 11-Gamma <dispatch@relay.directive88.org>";
  const unsubUrl = `${SITE_URL}/api/unsubscribe?token=${encodeURIComponent(token)}`;

  const textBody = [
    "DIRECTIVE 88-ALPHA // ORBITAL UPLINK CONFIRMED",
    "",
    "Your signal address is now registered for the weekly Observer Internal Log.",
    "",
    "What you will receive:",
    "- Every Sunday (18:00 UTC): Observer Unit 11-Gamma's clinical synthesis of the week's structural planetary shifts, plus the top verified global intercepts.",
    "- Zero trackers, zero ads, plain-English empirical reporting separated from causal [Inference].",
    "",
    `Browse the full archive (Dec 2019 to present): ${SITE_URL}/`,
    `RSS 2.0 Feed: ${SITE_URL}/rss.html`,
    "",
    `Unsubscribe with one click anytime: ${unsubUrl}`,
  ].join("\n");

  const htmlBody = `<!DOCTYPE html>
<html lang="en-AU">
<body style="margin:0;padding:24px;background:#070b0a;color:#d7e7e0;font-family:Consolas,'Courier New',monospace;line-height:1.6;">
  <div style="max-width:600px;margin:0 auto;background:#0c1412;border:1px solid #2e6052;border-top:3px solid #45e6a8;padding:24px;">
    <div style="margin-bottom:10px;">
      <img src="${SITE_URL}/favicon-96x96.png" alt="Directive 88-Alpha" width="28" height="28" style="display:inline-block;vertical-align:middle;border-radius:5px;border:1px solid #2e6052;margin-right:8px;">
      <span style="display:inline-block;vertical-align:middle;font-size:11px;letter-spacing:0.1em;color:#45e6a8;text-transform:uppercase;font-weight:700;">
        DIRECTIVE 88-ALPHA // ORBITAL UPLINK CONFIRMED
      </span>
    </div>
    <h1 style="margin:0 0 14px;font-size:20px;color:#f0faf6;">Welcome to Observer Unit 11-Gamma's Weekly Dispatch</h1>
    <p style="margin:0 0 12px;font-size:14px;color:#d7e7e0;">
      Your address is registered for the weekly <strong>Observer Internal Log</strong>, transmitted every Sunday after 18:00 UTC.
    </p>
    <p style="margin:0 0 16px;font-size:14px;color:#d7e7e0;">
      Each transmission pairs empirical global reporting from 29 international outlets with detached anthropological
      <span style="color:#f2c14e;background:rgba(242,193,78,0.14);padding:1px 5px;font-weight:700;">[Inference]</span>
      and a curated briefing of the week's most consequential events.
    </p>
    <div style="margin:20px 0;">
      <a href="${SITE_URL}/" style="display:inline-block;background:rgba(69,230,168,0.14);color:#45e6a8;border:1px solid #45e6a8;padding:10px 16px;text-decoration:none;font-size:13px;font-weight:700;text-transform:uppercase;">
        Open Live Archive (2019–Present)
      </a>
    </div>
    <hr style="border:none;border-top:1px dashed #1e3a32;margin:20px 0;">
    <p style="margin:0;font-size:12px;color:#84a498;">
      &copy; 2026 Directive 88-Alpha · Zero trackers · Zero ads · <a href="${SITE_URL}/rss.html" style="color:#5fd7e6;">RSS 2.0 Feed</a> ·
      <a href="${unsubUrl}" style="color:#84a498;">Unsubscribe</a>
    </p>
  </div>
</body>
</html>`;

  try {
    const resp = await fetch("https://api.resend.com/emails", {
      method: "POST",
      headers: {
        Authorization: `Bearer ${apiKey}`,
        "Content-Type": "application/json",
        "User-Agent": "Directive88-Alpha/1.0 (+https://directive88.org)",
      },
      body: JSON.stringify({
        from: fromAddress,
        to: [toEmail],
        subject: "Directive 88-Alpha // Orbital Uplink Confirmed",
        html: htmlBody,
        text: textBody,
        headers: {
          "List-Unsubscribe": `<${unsubUrl}>`,
          "List-Unsubscribe-Post": "List-Unsubscribe=One-Click",
        },
      }),
    });
    return { sent: resp.ok, status: resp.status };
  } catch (err) {
    return { sent: false, reason: String(err?.message || err) };
  }
}

export async function onRequestGet() {
  return new Response(JSON.stringify({ ok: false, error: "Method not allowed." }), {
    status: 405,
    headers: {
      "Content-Type": "application/json; charset=utf-8",
      "Cache-Control": "no-store",
      Allow: "POST",
    },
  });
}

const ALLOWED_ORIGINS = new Set([
  "https://directive88.org",
  "https://www.directive88.org",
]);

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

async function isRateLimited(request) {
  try {
    const ip = request.headers.get("CF-Connecting-IP");
    if (!ip || typeof caches === "undefined" || !caches.default) return false;
    const windowKey = Math.floor(Date.now() / 600000); // 10-minute fixed window
    const cacheUrl = `https://ratelimit.directive88.internal/subscribe/${encodeURIComponent(ip)}/${windowKey}`;
    const cacheKey = new Request(cacheUrl, { method: "GET" });
    const cached = await caches.default.match(cacheKey);
    const count = cached ? Number(await cached.text()) || 0 : 0;
    if (count >= 5) return true;
    await caches.default.put(
      cacheKey,
      new Response(String(count + 1), {
        headers: { "Cache-Control": "public, max-age=600" },
      })
    );
    return false;
  } catch {
    return false;
  }
}

export async function onRequestPost({ request, env, waitUntil }) {
  try {
    if (!env.SUBSCRIBERS_DB) {
      return jsonResponse({ ok: false, error: "Subscriber database not configured." }, 503);
    }

    if (!isAllowedRequestOrigin(request)) {
      return jsonResponse({ ok: false, error: "Forbidden origin." }, 403);
    }

    if (await isRateLimited(request)) {
      return jsonResponse(
        { ok: false, error: "Too many requests. Please wait a few minutes and try again." },
        429
      );
    }

    let body;
    try {
      body = await request.json();
    } catch {
      return jsonResponse({ ok: false, error: "Invalid JSON payload." }, 400);
    }

    // Silent success for bot honeypot field
    if (body && typeof body.website === "string" && body.website.trim().length > 0) {
      return jsonResponse({ ok: true, status: "subscribed" });
    }

    const rawEmail = typeof body?.email === "string" ? body.email.trim().toLowerCase() : "";
    if (!rawEmail || rawEmail.length > 254 || !EMAIL_REGEX.test(rawEmail)) {
      return jsonResponse({ ok: false, error: "Please enter a valid email address." }, 400);
    }

    const source = typeof body?.source === "string" ? body.source.slice(0, 64) : "website";
    const country = request.cf?.country || "";
    const nowIso = new Date().toISOString();
    const token = generateToken();

    const existing = await env.SUBSCRIBERS_DB.prepare(
      "SELECT id, status, unsubscribe_token FROM subscribers WHERE email = ?"
    )
      .bind(rawEmail)
      .first();

    if (existing) {
      if (existing.status === "active") {
        // Return identical confirmation payload to prevent subscriber email enumeration
        return jsonResponse({
          ok: true,
          status: "subscribed",
          message: "Uplink confirmed. Weekly Observer Internal Log transmissions queued.",
        });
      }
      const nextToken = existing.unsubscribe_token || token;
      await env.SUBSCRIBERS_DB.prepare(
        "UPDATE subscribers SET status = 'active', subscribed_at = ?, unsubscribed_at = NULL, unsubscribe_token = ?, source = ?, country = ? WHERE id = ?"
      )
        .bind(nowIso, nextToken, source, country, existing.id)
        .run();

      const emailPromise = sendWelcomeEmail(env, rawEmail, nextToken);
      if (typeof waitUntil === "function") waitUntil(emailPromise);
      else await emailPromise;

      return jsonResponse({
        ok: true,
        status: "subscribed",
        message: "Uplink confirmed. Weekly Observer Internal Log transmissions queued.",
      });
    }

    await env.SUBSCRIBERS_DB.prepare(
      "INSERT INTO subscribers (email, subscribed_at, source, country, status, unsubscribe_token) VALUES (?, ?, ?, ?, 'active', ?)"
    )
      .bind(rawEmail, nowIso, source, country, token)
      .run();

    const emailPromise = sendWelcomeEmail(env, rawEmail, token);
    if (typeof waitUntil === "function") waitUntil(emailPromise);
    else await emailPromise;

    return jsonResponse({
      ok: true,
      status: "subscribed",
      message: "Uplink confirmed. Weekly Observer Internal Log transmissions queued.",
    });
  } catch (err) {
    return jsonResponse({ ok: false, error: "Transmission failed. Please try again shortly." }, 500);
  }
}
