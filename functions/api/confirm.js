const SITE_URL = "https://directive88.org";
const VALID_CADENCES = new Set(["weekly", "daily", "both"]);

function normaliseCadence(raw) {
  const val = typeof raw === "string" ? raw.trim().toLowerCase() : "";
  return VALID_CADENCES.has(val) ? val : "weekly";
}

function cadenceLabel(cadence) {
  if (cadence === "daily") return "Daily Planetary Digest (after 22:00 UTC)";
  if (cadence === "both") return "Daily Planetary Digest + Sunday Weekly Synthesis";
  return "Weekly Observer Internal Log (Sundays after 18:00 UTC)";
}

function generateToken() {
  const bytes = new Uint8Array(16);
  crypto.getRandomValues(bytes);
  return Array.from(bytes, (b) => b.toString(16).padStart(2, "0")).join("");
}

function htmlPage(title, heading, message, ok = true, status = 200) {
  const accent = ok ? "#45e6a8" : "#f2c14e";
  return new Response(
    `<!DOCTYPE html>
<html lang="en-AU">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="theme-color" content="#070b0a">
  <meta name="color-scheme" content="dark">
  <title>${title} · Directive 88-Alpha</title>
</head>
<body style="margin:0;padding:32px 16px;background:#070b0a;color:#d7e7e0;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;line-height:1.65;">
  <main style="max-width:560px;margin:48px auto;background:#0c1412;border:1px solid #2e6052;border-top:3px solid ${accent};padding:28px;">
    <div style="display:flex;align-items:center;gap:12px;margin-bottom:14px;">
      <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="32" height="32" role="img" aria-label="Directive 88-Alpha emblem" style="display:block;background:#070b0a;border-radius:6px;flex-shrink:0;">
        <rect width="64" height="64" rx="12" fill="#070b0a"/>
        <circle cx="32" cy="32" r="20" fill="none" stroke="#45e6a8" stroke-width="2.4"/>
        <circle cx="32" cy="32" r="4.2" fill="none" stroke="#45e6a8" stroke-width="1.2"/>
        <circle cx="32" cy="32" r="1.6" fill="#45e6a8"/>
        <ellipse cx="32" cy="32" rx="30" ry="10.5" fill="none" stroke="#5fd7e6" stroke-width="2.2" transform="rotate(-42 32 32)"/>
        <circle cx="53.5" cy="12.5" r="4.4" fill="#f2c14e"/>
      </svg>
      <div style="font-family:'Cascadia Code',Consolas,'Courier New',monospace;font-size:12px;letter-spacing:0.1em;color:${accent};text-transform:uppercase;font-weight:700;">
        Directive 88-Alpha · Relay Control
      </div>
    </div>
    <h1 style="margin:0 0 12px;font-size:21px;color:#f0faf6;">${heading}</h1>
    <p style="margin:0 0 22px;font-size:15px;color:#d7e7e0;">${message}</p>
    <div style="display:flex;flex-wrap:wrap;gap:10px;">
      <a href="${SITE_URL}/" style="display:inline-block;background:rgba(69,230,168,0.14);color:#45e6a8;border:1px solid #45e6a8;padding:10px 16px;text-decoration:none;font-size:13px;font-weight:600;border-radius:4px;">
        Open Live Archive
      </a>
      <a href="${SITE_URL}/directorate" style="display:inline-block;background:#101c19;color:#5fd7e6;border:1px solid #2e6052;padding:10px 16px;text-decoration:none;font-size:13px;font-weight:600;border-radius:4px;">
        Directorate Briefings
      </a>
    </div>
  </main>
</body>
</html>`,
    {
      status,
      headers: {
        "Content-Type": "text/html; charset=utf-8",
        "Cache-Control": "no-store",
        "Referrer-Policy": "no-referrer",
        "X-Content-Type-Options": "nosniff",
        "X-Frame-Options": "DENY",
        "X-Robots-Tag": "noindex",
        "Content-Security-Policy":
          "default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; frame-ancestors 'none'",
      },
    }
  );
}

export async function onRequestGet({ request, env }) {
  if (!env.SUBSCRIBERS_DB) {
    return htmlPage(
      "Service Unavailable",
      "Subscriber Database Unavailable",
      "The relay database is temporarily unavailable. Please try opening your confirmation link again shortly.",
      false,
      503
    );
  }

  const url = new URL(request.url);
  const rawToken = String(url.searchParams.get("token") || "").trim();
  if (!/^[a-f0-9]{32}$/i.test(rawToken)) {
    return htmlPage(
      "Invalid Link",
      "Invalid Confirmation Link",
      "This confirmation link is incomplete or invalid. Please submit your email address again on directive88.org to receive a fresh link.",
      false,
      400
    );
  }

  let existing;
  try {
    existing = await env.SUBSCRIBERS_DB.prepare(
      "SELECT id, status, cadence, pending_cadence, confirm_expires_at FROM subscribers WHERE confirm_token = ?"
    )
      .bind(rawToken)
      .first();
  } catch {
    return htmlPage(
      "Service Error",
      "Unable to Verify Link",
      "We could not verify this confirmation link right now. Please try again shortly.",
      false,
      500
    );
  }

  if (!existing) {
    return htmlPage(
      "Link Expired",
      "Confirmation Link Used or Expired",
      "This confirmation link has already been used or is no longer valid. If you still wish to subscribe or update your cadence, submit your email again on directive88.org.",
      false,
      410
    );
  }

  const expiresMs = existing.confirm_expires_at ? Date.parse(existing.confirm_expires_at) : 0;
  if (!expiresMs || Number.isNaN(expiresMs) || Date.now() > expiresMs) {
    await env.SUBSCRIBERS_DB.prepare(
      "UPDATE subscribers SET confirm_token = NULL, confirm_expires_at = NULL, pending_cadence = NULL WHERE id = ?"
    )
      .bind(existing.id)
      .run();
    return htmlPage(
      "Link Expired",
      "Confirmation Link Expired",
      "Confirmation links expire after 24 hours for your security. Please submit your email again on directive88.org to receive a new confirmation link.",
      false,
      410
    );
  }

  const nextCadence = normaliseCadence(existing.pending_cadence || existing.cadence);
  const freshUnsubToken = generateToken();
  const nowIso = new Date().toISOString();
  const wasActive = existing.status === "active";

  await env.SUBSCRIBERS_DB.prepare(
    "UPDATE subscribers SET status = 'active', cadence = ?, subscribed_at = ?, unsubscribed_at = NULL, unsubscribe_token = ?, confirm_token = NULL, confirm_expires_at = NULL, pending_cadence = NULL WHERE id = ?"
  )
    .bind(nextCadence, nowIso, freshUnsubToken, existing.id)
    .run();

  const heading = wasActive ? "Briefing Cadence Updated" : "Subscription Confirmed";
  const msg = wasActive
    ? `Your Directive 88-Alpha email preference is now updated to the ${cadenceLabel(nextCadence)}. Every email includes a 1-click unsubscribe link.`
    : `Your email address is now confirmed for the Directive 88-Alpha ${cadenceLabel(nextCadence)}. Every email is ad-free, zero-tracker, and includes a 1-click unsubscribe link.`;

  return htmlPage("Confirmed", heading, msg, true, 200);
}
