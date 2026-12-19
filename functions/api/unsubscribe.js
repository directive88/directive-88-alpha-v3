const SITE_URL = "https://directive88.org";

function htmlPage(title, heading, message, ok = true) {
  const accent = ok ? "#45e6a8" : "#f2c14e";
  return new Response(
    `<!DOCTYPE html>
<html lang="en-AU">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>${title} // DIRECTIVE 88-ALPHA</title>
</head>
<body style="margin:0;padding:32px 16px;background:#070b0a;color:#d7e7e0;font-family:'Cascadia Code',Consolas,'Courier New',monospace;line-height:1.65;">
  <main style="max-width:560px;margin:48px auto;background:#0c1412;border:1px solid #2e6052;border-top:3px solid ${accent};padding:28px;">
    <div style="font-size:12px;letter-spacing:0.1em;color:${accent};text-transform:uppercase;margin-bottom:10px;">
      DIRECTIVE 88-ALPHA // RELAY CONTROL
    </div>
    <h1 style="margin:0 0 12px;font-size:20px;color:#f0faf6;">${heading}</h1>
    <p style="margin:0 0 22px;font-size:14px;color:#d7e7e0;">${message}</p>
    <a href="${SITE_URL}/" style="display:inline-block;background:rgba(69,230,168,0.12);color:#45e6a8;border:1px solid #45e6a8;padding:9px 16px;text-decoration:none;font-size:13px;text-transform:uppercase;">
      Return to Directive 88-Alpha
    </a>
  </main>
</body>
</html>`,
    {
      status: ok ? 200 : 400,
      headers: {
        "Content-Type": "text/html; charset=utf-8",
        "Cache-Control": "no-store",
        "Referrer-Policy": "no-referrer",
        "X-Content-Type-Options": "nosniff",
        "X-Frame-Options": "DENY",
        "X-Robots-Tag": "noindex",
        "Content-Security-Policy": "default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; frame-ancestors 'none'",
      },
    }
  );
}

async function processUnsubscribe(env, token) {
  if (!env.SUBSCRIBERS_DB) {
    return { ok: false, status: 503, message: "Subscriber database is currently unavailable." };
  }
  const cleaned = String(token || "").trim();
  if (!cleaned || cleaned.length < 16) {
    return { ok: false, status: 400, message: "Invalid or missing unsubscribe token." };
  }

  const existing = await env.SUBSCRIBERS_DB.prepare(
    "SELECT id, status FROM subscribers WHERE unsubscribe_token = ?"
  )
    .bind(cleaned)
    .first();

  if (!existing) {
    return { ok: false, status: 404, message: "This unsubscribe link is invalid or has already expired." };
  }

  if (existing.status !== "unsubscribed") {
    await env.SUBSCRIBERS_DB.prepare(
      "UPDATE subscribers SET status = 'unsubscribed', unsubscribed_at = ?, confirm_token = NULL, confirm_expires_at = NULL, pending_cadence = NULL WHERE id = ?"
    )
      .bind(new Date().toISOString(), existing.id)
      .run();
  }

  return {
    ok: true,
    status: 200,
    message: "Your address has been unsubscribed from all Directive 88-Alpha email dispatches. You can still follow the archive anytime via the website or RSS 2.0 feed.",
  };
}

export async function onRequestGet({ request, env }) {
  const url = new URL(request.url);
  const token = url.searchParams.get("token");
  const result = await processUnsubscribe(env, token);
  return htmlPage(
    result.ok ? "Unsubscribed" : "Unsubscribe Error",
    result.ok ? "Transmission Uplink Terminated" : "Unable to Process Request",
    result.message,
    result.ok
  );
}

export async function onRequestPost({ request, env }) {
  // RFC 8058 One-Click List-Unsubscribe-Post support
  const url = new URL(request.url);
  let token = url.searchParams.get("token") || "";
  if (!token) {
    try {
      const data = await request.json();
      token = data?.token || "";
    } catch {
      // Ignore form body when token is in query string
    }
  }
  const result = await processUnsubscribe(env, token);
  return new Response(JSON.stringify({ ok: result.ok, message: result.message }), {
    status: result.status,
    headers: {
      "Content-Type": "application/json; charset=utf-8",
      "Cache-Control": "no-store",
      "Referrer-Policy": "no-referrer",
      "X-Content-Type-Options": "nosniff",
      "X-Robots-Tag": "noindex",
    },
  });
}
