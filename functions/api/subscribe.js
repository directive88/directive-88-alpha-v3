const EMAIL_REGEX = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;
const SITE_URL = "https://directive88.org";

function jsonResponse(payload, status = 200) {
  return new Response(JSON.stringify(payload), {
    status,
    headers: {
      "Content-Type": "application/json; charset=utf-8",
      "Cache-Control": "no-store",
      "X-Content-Type-Options": "nosniff",
      "Referrer-Policy": "no-referrer",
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

  const fromAddress = env.EMAIL_FROM || "Directive 88-Alpha <dispatch@relay.directive88.org>";
  const replyTo = typeof env.REPLY_TO === "string" ? env.REPLY_TO.trim() : "";
  const unsubUrl = `${SITE_URL}/api/unsubscribe?token=${encodeURIComponent(token)}`;

  const textBody = [
    "Directive 88-Alpha: Weekly Dispatch Confirmed",
    "",
    "Your email address is now registered for the Directive 88-Alpha weekly Observer Internal Log, sent every Sunday after 18:00 UTC.",
    "",
    "Each weekly dispatch pairs sourced global reporting from 29 international outlets with detached [Inference] analysis and top archive links from the cycle.",
    "",
    `Open Live Archive (2019 to present): ${SITE_URL}/`,
    `RSS 2.0 Feed: ${SITE_URL}/rss`,
    "",
    "You are receiving this confirmation because you subscribed at https://directive88.org.",
    `Unsubscribe with one click anytime: ${unsubUrl}`,
  ].join("\n");

  const htmlBody = `<!DOCTYPE html>
<html lang="en-AU">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>Directive 88-Alpha Subscription Confirmed</title>
</head>
<body style="margin:0;padding:24px 16px;background:#f6f8f7;color:#18221f;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;line-height:1.6;">
  <div style="max-width:600px;margin:0 auto;background:#ffffff;border:1px solid #d5dfdc;border-top:3px solid #1f7a5c;padding:28px;">
    <div style="font-size:12px;letter-spacing:0.08em;color:#1f7a5c;text-transform:uppercase;font-weight:700;margin-bottom:8px;">
      Directive 88-Alpha
    </div>
    <h1 style="margin:0 0 14px;font-size:20px;line-height:1.3;color:#0f1916;">Weekly Dispatch Confirmed</h1>
    <p style="margin:0 0 12px;font-size:15px;color:#18221f;">
      Your email address is now registered for the Directive 88-Alpha weekly <strong>Observer Internal Log</strong>, sent every Sunday after 18:00 UTC.
    </p>
    <p style="margin:0 0 18px;font-size:15px;color:#18221f;">
      Each weekly dispatch pairs sourced global reporting from 29 international outlets with detached
      <span style="font-family:Consolas,'Courier New',monospace;color:#744210;background:#fef9eb;border:1px solid #ecd69c;padding:1px 5px;font-weight:700;">[Inference]</span>
      analysis and top archive links from the cycle.
    </p>
    <div style="margin:20px 0;">
      <a href="${SITE_URL}/" style="display:inline-block;background:#1f7a5c;color:#ffffff;padding:10px 18px;text-decoration:none;font-size:14px;font-weight:600;border-radius:4px;">
        Open Live Archive (2019 to present)
      </a>
    </div>
    <hr style="border:none;border-top:1px solid #e3ebe8;margin:22px 0 14px;">
    <p style="margin:0 0 6px;font-size:12px;color:#4a5e58;">
      You are receiving this confirmation because you subscribed at <a href="${SITE_URL}/" style="color:#135e46;">directive88.org</a>.
    </p>
    <p style="margin:0;font-size:12px;color:#4a5e58;">
      <a href="${SITE_URL}/rss" style="color:#135e46;">RSS 2.0 Feed</a> &middot;
      <a href="${unsubUrl}" style="color:#4a5e58;">Unsubscribe with one click</a>
    </p>
  </div>
</body>
</html>`;

  const emailPayload = {
    from: fromAddress,
    to: [toEmail],
    subject: "Directive 88-Alpha: Weekly dispatch subscription confirmed",
    html: htmlBody,
    text: textBody,
    headers: {
      "List-Unsubscribe": `<${unsubUrl}>`,
      "List-Unsubscribe-Post": "List-Unsubscribe=One-Click",
    },
  };
  if (replyTo) {
    emailPayload.reply_to = replyTo;
  }

  try {
    const resp = await fetch("https://api.resend.com/emails", {
      method: "POST",
      headers: {
        Authorization: `Bearer ${apiKey}`,
        "Content-Type": "application/json",
        "User-Agent": "Directive88-Alpha/1.0 (+https://directive88.org)",
      },
      body: JSON.stringify(emailPayload),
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
      "X-Content-Type-Options": "nosniff",
      "Referrer-Policy": "no-referrer",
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
          message: "Uplink confirmed. Weekly Observer Internal Log queued (check junk if the welcome note does not arrive shortly).",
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
        message: "Uplink confirmed. Weekly Observer Internal Log queued (check junk if the welcome note does not arrive shortly).",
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
      message: "Uplink confirmed. Weekly Observer Internal Log queued (check junk if the welcome note does not arrive shortly).",
    });
  } catch (err) {
    return jsonResponse({ ok: false, error: "Transmission failed. Please try again shortly." }, 500);
  }
}
