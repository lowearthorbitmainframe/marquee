// Receives batches of anonymous usage events from the app and stores them for the /stats page.
// Nothing personal comes in: the install ID is a random number made on the phone, and the
// sender's IP address is not stored.

const MAX_EVENTS = 200;
const NAME = /^[a-z][a-z0-9_]{1,31}$/;

function reply(status, body = { ok: status < 300 }) {
  return new Response(JSON.stringify(body), { status, headers: { "Content-Type": "application/json" } });
}

const text = (value, max) => (value == null ? null : String(value).slice(0, max));

export async function onRequestPost({ request, env }) {
  if (request.headers.get("X-Scenester-App") !== "1") return reply(404, { ok: false });
  if (Number(request.headers.get("Content-Length") || 0) > 256_000) return reply(413, { ok: false });
  let batch;
  try {
    batch = await request.json();
  } catch {
    return reply(400, { ok: false });
  }
  const install = text(batch.install, 64);
  if (!install || !Array.isArray(batch.events)) return reply(400, { ok: false });
  const version = text(batch.version, 20);
  const build = ["store", "testflight", "debug"].includes(batch.build) ? batch.build : "store";

  const now = Date.now();
  const rows = [];
  for (const e of batch.events.slice(0, MAX_EVENTS)) {
    if (!e || !NAME.test(e.n || "")) continue;
    let ts = Date.parse(e.t);
    // Phones queue events while offline; keep up to two weeks back, and nothing from the future.
    if (!Number.isFinite(ts) || ts < now - 14 * 86400e3) continue;
    ts = Math.min(ts, now);
    const iso = new Date(ts).toISOString();
    let props = null;
    if (e.p && typeof e.p === "object") {
      const clean = {};
      for (const [k, v] of Object.entries(e.p).slice(0, 12)) {
        if (/^[a-z_]{1,24}$/.test(k) && v != null) clean[k] = String(v).slice(0, 200);
      }
      if (Object.keys(clean).length) props = JSON.stringify(clean);
    }
    rows.push(
      env.DB.prepare(
        "INSERT INTO events (ts, day, install, session, name, region, props, app_version, build) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)"
      ).bind(iso, iso.slice(0, 10), install, text(e.s, 64) || "", e.n, text(e.c, 40), props, version, build)
    );
  }
  if (rows.length) await env.DB.batch(rows);
  return reply(200, { ok: true, saved: rows.length });
}
