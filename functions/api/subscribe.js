const EMAIL_REGEX = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;
const SITE_URL = "https://directive88.org";
const VALID_CADENCES = new Set(["weekly", "daily", "both"]);
const EXPECTED_TURNSTILE_ACTION = "subscribe";
const CONFIRM_TTL_MS = 24 * 60 * 60 * 1000; // 24 hours

function normaliseCadence(raw) {
  const val = typeof raw === "string" ? raw.trim().toLowerCase() : "";
  return VALID_CADENCES.has(val) ? val : "weekly";
}

function cadenceSummary(cadence) {
  if (cadence === "daily") {
    return {
      label: "Daily Planetary Digest",
      schedule: "every evening after 22:00 UTC (whenever 3+ intercepts are logged)",
    };
  }
  if (cadence === "both") {
    return {
      label: "Daily Planetary Digest + Sunday Weekly Synthesis",
      schedule: "every evening after 22:00 UTC plus the Sunday 18:00 UTC Observer Internal Log",
    };
  }
  return {
    label: "Weekly Observer Internal Log",
    schedule: "every Sunday after 18:00 UTC",
  };
}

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

async function ensureSchemaColumns(db) {
  for (const sql of [
    "ALTER TABLE subscribers ADD COLUMN cadence TEXT NOT NULL DEFAULT 'weekly'",
    "ALTER TABLE subscribers ADD COLUMN confirm_token TEXT",
    "ALTER TABLE subscribers ADD COLUMN confirm_expires_at TEXT",
    "ALTER TABLE subscribers ADD COLUMN pending_cadence TEXT",
  ]) {
    try {
      await db.prepare(sql).run();
    } catch {
      // Column already exists or handled concurrently.
    }
  }
}

async function verifyTurnstile(env, token, remoteIp) {
  const secret = typeof env.TURNSTILE_SECRET === "string" ? env.TURNSTILE_SECRET.trim() : "";
  const expectedHostnames = new Set(
    String(env.TURNSTILE_HOSTNAMES || "")
      .split(",")
      .map((h) => h.trim().toLowerCase())
      .filter(Boolean)
  );

  if (
    !secret ||
    expectedHostnames.size === 0 ||
    typeof token !== "string" ||
    token.length === 0 ||
    token.length > 2048
  ) {
    return false;
  }

  const form = new URLSearchParams({
    secret,
    response: token,
  });
  if (remoteIp) {
    form.set("remoteip", remoteIp);
  }

  let result;
  try {
    const resp = await fetch("https://challenges.cloudflare.com/turnstile/v0/siteverify", {
      method: "POST",
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
      signal: AbortSignal.timeout(10_000),
      body: form,
    });
    if (!resp.ok) return false;
    result = await resp.json();
  } catch {
    // Fail closed on network, timeout, or JSON errors.
    return false;
  }

  return (
    result?.success === true &&
    result?.action === EXPECTED_TURNSTILE_ACTION &&
    typeof result?.hostname === "string" &&
    expectedHostnames.has(result.hostname.toLowerCase())
  );
}

async function sendConfirmationEmail(env, toEmail, confirmToken, cadence = "weekly", isCadenceChange = false) {
  const apiKey = env.RESEND_API_KEY;
  if (!apiKey) return { sent: false, reason: "RESEND_API_KEY not configured" };

  const fromAddress = env.EMAIL_FROM || "Directive 88-Alpha <dispatch@relay.directive88.org>";
  const replyTo = typeof env.REPLY_TO === "string" ? env.REPLY_TO.trim() : "";
  const confirmUrl = `${SITE_URL}/api/confirm?token=${encodeURIComponent(confirmToken)}`;
  const meta = cadenceSummary(cadence);

  const subject = isCadenceChange
    ? "Directive 88-Alpha: Confirm your briefing cadence update"
    : "Directive 88-Alpha: Confirm your email briefing subscription";
  const heading = isCadenceChange
    ? "Confirm Your Cadence Update"
    : "Confirm Your Briefing Subscription";
  const buttonLabel = isCadenceChange ? "Confirm Cadence Update" : "Confirm Subscription";
  const introLine = isCadenceChange
    ? `Someone requested switching your Directive 88-Alpha email briefings to the ${meta.label}, sent ${meta.schedule}.`
    : `Please confirm your email address to start receiving the Directive 88-Alpha ${meta.label}, sent ${meta.schedule}.`;

  const textBody = [
    `Directive 88-Alpha: ${heading}`,
    "",
    introLine,
    "",
    `Confirm here (link expires in 24 hours): ${confirmUrl}`,
    "",
    "Each briefing pairs sourced global reporting from 29 international outlets with detached [Inference] analysis and direct archive links.",
    "",
    "If you did not request this, simply ignore this email. No changes will be made unless you click the confirmation link above.",
    "",
    `Live Archive: ${SITE_URL}/`,
    `Directorate Briefings: ${SITE_URL}/directorate`,
    `RSS 2.0 Feed: ${SITE_URL}/rss`,
  ].join("\n");

  const htmlBody = `<!DOCTYPE html>
<html lang="en-AU">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>${heading} · Directive 88-Alpha</title>
</head>
<body style="margin:0;padding:24px 16px;background:#f6f8f7;color:#18221f;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;line-height:1.6;">
  <div style="max-width:600px;margin:0 auto;background:#ffffff;border:1px solid #d5dfdc;border-top:3px solid #1f7a5c;padding:28px;">
    <div style="font-size:12px;letter-spacing:0.08em;color:#1f7a5c;text-transform:uppercase;font-weight:700;margin-bottom:8px;">
      Directive 88-Alpha
    </div>
    <h1 style="margin:0 0 14px;font-size:20px;line-height:1.3;color:#0f1916;">${heading}</h1>
    <p style="margin:0 0 14px;font-size:15px;color:#18221f;">${introLine}</p>
    <div style="margin:22px 0;">
      <a href="${confirmUrl}" style="display:inline-block;background:#1f7a5c;color:#ffffff;padding:12px 22px;text-decoration:none;font-size:15px;font-weight:600;border-radius:4px;">
        ${buttonLabel}
      </a>
    </div>
    <p style="margin:0 0 14px;font-size:13px;color:#4a5e58;">
      This confirmation link expires in 24 hours. If you did not request this, you can safely ignore this message and nothing will change.
    </p>
    <p style="margin:0 0 18px;font-size:14px;color:#18221f;">
      Each briefing pairs sourced global reporting from 29 international outlets with detached
      <span style="font-family:Consolas,'Courier New',monospace;color:#744210;background:#fef9eb;border:1px solid #ecd69c;padding:1px 5px;font-weight:700;">[Inference]</span>
      analysis and direct archive links.
    </p>
    <hr style="border:none;border-top:1px solid #e3ebe8;margin:20px 0 14px;">
    <p style="margin:0;font-size:12px;color:#4a5e58;">
      <a href="${SITE_URL}/" style="color:#135e46;">Live Archive</a> &middot;
      <a href="${SITE_URL}/directorate" style="color:#135e46;">Directorate Briefings</a> &middot;
      <a href="${SITE_URL}/rss" style="color:#135e46;">RSS 2.0 Feed</a>
    </p>
  </div>
</body>
</html>`;

  const emailPayload = {
    from: fromAddress,
    to: [toEmail],
    subject,
    html: htmlBody,
    text: textBody,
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

const GENERIC_CHECK_INBOX_MSG =
  "Check your inbox to confirm your briefing subscription (check junk if the link does not arrive within a minute).";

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
    const contentType = request.headers.get("Content-Type") || "";
    try {
      if (contentType.includes("application/json")) {
        body = await request.json();
      } else if (
        contentType.includes("multipart/form-data") ||
        contentType.includes("application/x-www-form-urlencoded")
      ) {
        const fd = await request.formData();
        body = Object.fromEntries(fd.entries());
      } else {
        body = await request.json();
      }
    } catch {
      return jsonResponse({ ok: false, error: "Invalid request payload." }, 400);
    }

    // Silent success for bot honeypot field
    if (body && typeof body.website === "string" && body.website.trim().length > 0) {
      return jsonResponse({ ok: true, status: "pending", message: GENERIC_CHECK_INBOX_MSG });
    }

    // Canonical server-side Cloudflare Turnstile verification (fail closed)
    const turnstileToken =
      typeof body?.["cf-turnstile-response"] === "string" ? body["cf-turnstile-response"].trim() : "";
    const clientIp = request.headers.get("CF-Connecting-IP") || "";
    const verified = await verifyTurnstile(env, turnstileToken, clientIp);
    if (!verified) {
      return jsonResponse(
        { ok: false, error: "Human verification failed. Please retry in a moment." },
        403
      );
    }

    const rawEmail = typeof body?.email === "string" ? body.email.trim().toLowerCase() : "";
    if (!rawEmail || rawEmail.length > 254 || !EMAIL_REGEX.test(rawEmail)) {
      return jsonResponse({ ok: false, error: "Please enter a valid email address." }, 400);
    }

    const cadence = normaliseCadence(body?.cadence);
    const source = typeof body?.source === "string" ? body.source.slice(0, 64) : "website";
    const country = request.cf?.country || "";
    const nowIso = new Date().toISOString();
    const confirmToken = generateToken();
    const confirmExpiresAt = new Date(Date.now() + CONFIRM_TTL_MS).toISOString();

    let existing;
    try {
      existing = await env.SUBSCRIBERS_DB.prepare(
        "SELECT id, status, cadence FROM subscribers WHERE email = ?"
      )
        .bind(rawEmail)
        .first();
    } catch {
      await ensureSchemaColumns(env.SUBSCRIBERS_DB);
      existing = await env.SUBSCRIBERS_DB.prepare(
        "SELECT id, status, cadence FROM subscribers WHERE email = ?"
      )
        .bind(rawEmail)
        .first();
    }

    if (existing) {
      if (existing.status === "active") {
        // Same cadence: return generic message without leaking subscription state or sending duplicate mail
        if (normaliseCadence(existing.cadence) === cadence) {
          return jsonResponse({
            ok: true,
            status: "pending",
            cadence,
            message: GENERIC_CHECK_INBOX_MSG,
          });
        }
        // Different cadence: keep active cadence untouched until email owner confirms via inbox link
        await env.SUBSCRIBERS_DB.prepare(
          "UPDATE subscribers SET confirm_token = ?, confirm_expires_at = ?, pending_cadence = ?, source = ? WHERE id = ?"
        )
          .bind(confirmToken, confirmExpiresAt, cadence, source, existing.id)
          .run();

        const emailPromise = sendConfirmationEmail(env, rawEmail, confirmToken, cadence, true);
        if (typeof waitUntil === "function") waitUntil(emailPromise);
        else await emailPromise;

        return jsonResponse({
          ok: true,
          status: "pending",
          cadence,
          message: GENERIC_CHECK_INBOX_MSG,
        });
      }

      // Previously unsubscribed or still pending: NEVER reactivate without email confirmation
      await env.SUBSCRIBERS_DB.prepare(
        "UPDATE subscribers SET confirm_token = ?, confirm_expires_at = ?, pending_cadence = ?, source = ?, country = ? WHERE id = ?"
      )
        .bind(confirmToken, confirmExpiresAt, cadence, source, country, existing.id)
        .run();

      const emailPromise = sendConfirmationEmail(env, rawEmail, confirmToken, cadence, false);
      if (typeof waitUntil === "function") waitUntil(emailPromise);
      else await emailPromise;

      return jsonResponse({
        ok: true,
        status: "pending",
        cadence,
        message: GENERIC_CHECK_INBOX_MSG,
      });
    }

    // Brand new address: insert as pending until confirmed via inbox link
    const initialUnsubToken = generateToken();
    await env.SUBSCRIBERS_DB.prepare(
      "INSERT INTO subscribers (email, subscribed_at, source, country, status, unsubscribe_token, cadence, confirm_token, confirm_expires_at, pending_cadence) VALUES (?, ?, ?, ?, 'pending', ?, ?, ?, ?, ?)"
    )
      .bind(
        rawEmail,
        nowIso,
        source,
        country,
        initialUnsubToken,
        cadence,
        confirmToken,
        confirmExpiresAt,
        cadence
      )
      .run();

    const emailPromise = sendConfirmationEmail(env, rawEmail, confirmToken, cadence, false);
    if (typeof waitUntil === "function") waitUntil(emailPromise);
    else await emailPromise;

    return jsonResponse({
      ok: true,
      status: "pending",
      cadence,
      message: GENERIC_CHECK_INBOX_MSG,
    });
  } catch {
    return jsonResponse({ ok: false, error: "Transmission failed. Please try again shortly." }, 500);
  }
}
