const EMAIL_REGEX = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;

function jsonResponse(payload, status = 200) {
  return new Response(JSON.stringify(payload), {
    status,
    headers: {
      "Content-Type": "application/json; charset=utf-8",
      "Cache-Control": "no-store",
    },
  });
}

export async function onRequestGet({ env }) {
  try {
    if (!env.SUBSCRIBERS_DB) {
      return jsonResponse({ ok: false, error: "Subscriber database not configured." }, 503);
    }
    const row = await env.SUBSCRIBERS_DB.prepare("SELECT COUNT(*) AS total FROM subscribers").first();
    return jsonResponse({ ok: true, subscribers: Number(row?.total || 0) });
  } catch (err) {
    return jsonResponse({ ok: false, error: "Unable to query subscriber count." }, 500);
  }
}

export async function onRequestPost({ request, env }) {
  try {
    if (!env.SUBSCRIBERS_DB) {
      return jsonResponse({ ok: false, error: "Subscriber database not configured." }, 503);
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

    try {
      await env.SUBSCRIBERS_DB.prepare(
        "INSERT INTO subscribers (email, subscribed_at, source, country) VALUES (?, ?, ?, ?)"
      )
        .bind(rawEmail, nowIso, source, country)
        .run();

      return jsonResponse({
        ok: true,
        status: "subscribed",
        message: "Uplink confirmed. Weekly Observer Internal Log transmissions queued.",
      });
    } catch (dbErr) {
      const msg = String(dbErr?.message || dbErr || "");
      if (msg.toLowerCase().includes("unique")) {
        return jsonResponse({
          ok: true,
          status: "already_subscribed",
          message: "Signal already registered for weekly Observer Internal Log dispatches.",
        });
      }
      throw dbErr;
    }
  } catch (err) {
    return jsonResponse({ ok: false, error: "Transmission failed. Please try again shortly." }, 500);
  }
}
