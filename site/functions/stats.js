// heyscenester.app/stats: the private report for Scenester's usage counter (functions/api/events.js).
// Password-protected: the browser asks for a password, which is the STATS_PASSWORD secret
// (any username). ?days=7|30|90|365 picks the period; ?all=1 includes TestFlight and debug builds.

const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
const num = n => Number(n || 0).toLocaleString("en-US");
const pct = (a, b) => (b ? Math.round((100 * a) / b) + "%" : "–");
const mins = s => (s == null ? "–" : s < 60 ? Math.round(s) + "s" : (s / 60).toFixed(1) + " min");

function authorized(request, env) {
  if (!env.STATS_PASSWORD) return false;
  const header = request.headers.get("Authorization") || "";
  if (!header.startsWith("Basic ")) return false;
  let decoded = "";
  try { decoded = atob(header.slice(6)); } catch { return false; }
  const password = decoded.slice(decoded.indexOf(":") + 1);
  // Constant-time comparison.
  const a = new TextEncoder().encode(password), b = new TextEncoder().encode(env.STATS_PASSWORD);
  if (a.length !== b.length) return false;
  let diff = 0;
  for (let i = 0; i < a.length; i++) diff |= a[i] ^ b[i];
  return diff === 0;
}

function table(title, rows, columns, note = "") {
  if (!rows.length) return `<section><h2>${esc(title)}</h2><p class="muted">Nothing yet.</p></section>`;
  const max = Math.max(...rows.map(r => Number(r[columns[1][0]]) || 0), 1);
  const head = columns.map(([, label]) => `<th>${esc(label)}</th>`).join("");
  const body = rows.map(r => "<tr>" + columns.map(([key, , fmt], i) => {
    const v = r[key];
    const shown = fmt ? fmt(v, r) : typeof v === "number" ? num(v) : esc(v || "(none)");
    const bar = i === 1 ? `<span class="bar" style="width:${Math.round((100 * (Number(v) || 0)) / max)}%"></span>` : "";
    return `<td>${bar}<span>${shown}</span></td>`;
  }).join("") + "</tr>").join("");
  return `<section><h2>${esc(title)}</h2>${note ? `<p class="muted">${note}</p>` : ""}<table><tr>${head}</tr>${body}</table></section>`;
}

export async function onRequestGet({ request, env }) {
  if (!authorized(request, env)) {
    return new Response("Password required.", { status: 401, headers: { "WWW-Authenticate": 'Basic realm="Scenester stats"' } });
  }
  const url = new URL(request.url);
  const days = [7, 30, 90, 365].includes(Number(url.searchParams.get("days"))) ? Number(url.searchParams.get("days")) : 30;
  const all = url.searchParams.get("all") === "1";
  const since = new Date(Date.now() - (days - 1) * 86400e3).toISOString().slice(0, 10);
  const builds = all ? "" : "AND build = 'store'";
  const W = `day >= ?1 ${builds}`;
  const q = (sql, ...extra) => env.DB.prepare(sql).bind(since, ...extra).all().then(r => r.results);
  const prop = k => `json_extract(props, '$.${k}')`;

  const [totals] = await q(`SELECT
      COUNT(DISTINCT install) AS people,
      SUM(name = 'session_start') AS sessions,
      SUM(name = 'event_open') AS opens,
      SUM(name = 'ticket') AS tickets,
      COUNT(DISTINCT CASE WHEN name = 'ticket' THEN install END) AS ticket_people,
      SUM(name = 'first_open') AS new_people,
      AVG(CASE WHEN name = 'session_end' THEN CAST(${prop("secs")} AS REAL) END) AS avg_secs,
      SUM(CASE WHEN name = 'session_end' THEN CAST(${prop("secs")} AS REAL) END) AS total_secs
    FROM events WHERE ${W}`);

  const [daily, hosts, ticketCities, ticketKinds, ticketVenues, ticketShows, actions, cities, tabs, searches, links, retention, hours] = await Promise.all([
    q(`SELECT day, COUNT(DISTINCT install) AS people, SUM(name = 'session_start') AS sessions,
         AVG(CASE WHEN name = 'session_end' THEN CAST(${prop("secs")} AS REAL) END) AS avg_secs,
         SUM(name = 'event_open') AS opens, SUM(name = 'ticket') AS tickets, SUM(name = 'first_open') AS new_people
       FROM events WHERE ${W} GROUP BY day ORDER BY day DESC`),
    q(`SELECT ${prop("host")} AS label, COUNT(*) AS n, COUNT(DISTINCT install) AS people FROM events WHERE ${W} AND name = 'ticket' GROUP BY label ORDER BY n DESC LIMIT 25`),
    q(`SELECT region AS label, COUNT(*) AS n, COUNT(DISTINCT install) AS people FROM events WHERE ${W} AND name = 'ticket' GROUP BY label ORDER BY n DESC LIMIT 45`),
    q(`SELECT ${prop("category")} AS label, COUNT(*) AS n,
         (SELECT COUNT(*) FROM events o WHERE o.day >= ?1 ${builds} AND o.name = 'event_open' AND json_extract(o.props, '$.category') = ${prop("category")}) AS opens
       FROM events WHERE ${W} AND name = 'ticket' GROUP BY label ORDER BY n DESC`),
    q(`SELECT ${prop("venue")} AS label, region, COUNT(*) AS n FROM events WHERE ${W} AND name = 'ticket' GROUP BY label, region ORDER BY n DESC LIMIT 40`),
    q(`SELECT ${prop("title")} AS label, region, COUNT(*) AS n FROM events WHERE ${W} AND name = 'ticket' GROUP BY ${prop("event")} ORDER BY n DESC LIMIT 25`),
    q(`SELECT name AS label, COUNT(*) AS n, COUNT(DISTINCT install) AS people FROM events WHERE ${W} GROUP BY name ORDER BY n DESC`),
    q(`SELECT region AS label, COUNT(DISTINCT install) AS people, COUNT(*) AS n FROM events WHERE ${W} AND region IS NOT NULL GROUP BY region ORDER BY people DESC LIMIT 45`),
    q(`SELECT ${prop("tab")} AS label, COUNT(*) AS n, COUNT(DISTINCT install) AS people FROM events WHERE ${W} AND name = 'tab' GROUP BY label ORDER BY n DESC`),
    q(`SELECT ${prop("q")} AS label, COUNT(*) AS n, COUNT(DISTINCT install) AS people FROM events WHERE ${W} AND name = 'search' GROUP BY label ORDER BY people DESC, n DESC LIMIT 40`),
    q(`SELECT ${prop("kind")} AS label, COUNT(*) AS n, COUNT(DISTINCT install) AS people FROM events WHERE ${W} AND name = 'link' GROUP BY label ORDER BY n DESC`),
    q(`WITH firsts AS (SELECT install, MIN(day) AS first FROM events WHERE 1 ${builds} GROUP BY install HAVING first >= ?1),
            seen AS (SELECT DISTINCT install, day FROM events WHERE 1 ${builds})
       SELECT COUNT(*) AS cohort,
         SUM(EXISTS (SELECT 1 FROM seen s WHERE s.install = f.install AND julianday(s.day) - julianday(f.first) BETWEEN 1 AND 6)) AS week1,
         SUM(EXISTS (SELECT 1 FROM seen s WHERE s.install = f.install AND julianday(s.day) - julianday(f.first) BETWEEN 7 AND 29)) AS later,
         SUM(julianday('now') - julianday(f.first) >= 7) AS old_enough
       FROM firsts f`),
    q(`SELECT CAST(${prop("hour")} AS INTEGER) AS label, COUNT(*) AS n FROM events WHERE ${W} AND name = 'session_start' AND ${prop("hour")} IS NOT NULL GROUP BY label ORDER BY label`),
  ]);

  const t = totals || {};
  const r = retention[0] || {};
  const period = [7, 30, 90, 365].map(d => d === days ? `<b>${d} days</b>` : `<a href="?days=${d}${all ? "&all=1" : ""}">${d} days</a>`).join(" · ");
  const hourName = h => (h === 0 ? "12 am" : h < 12 ? `${h} am` : h === 12 ? "12 pm" : `${h - 12} pm`);

  const html = `<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex"><title>Scenester stats</title><style>
body{font:15px/1.45 -apple-system,system-ui,sans-serif;background:#111;color:#eee;margin:0;padding:20px;max-width:980px;margin:auto}
a{color:#f5a623} h1{margin:0 0 4px} h2{font-size:17px;margin:28px 0 8px} .muted{color:#999;font-size:13px;margin:4px 0}
.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(170px,1fr));gap:10px;margin-top:16px}
.card{background:#1c1c1c;border-radius:10px;padding:12px}.card b{display:block;font-size:24px}.card span{color:#aaa;font-size:13px}
table{border-collapse:collapse;width:100%;font-size:14px}th{text-align:left;color:#999;font-weight:500;padding:4px 8px;border-bottom:1px solid #333}
td{padding:4px 8px;border-bottom:1px solid #222;position:relative;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:360px}
td span{position:relative}.bar{position:absolute;left:0;top:3px;bottom:3px;background:#f5a62333;border-radius:3px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(420px,1fr));gap:0 28px}
</style></head><body>
<h1>Scenester stats</h1>
<p class="muted">${period} · ${all ? `<a href="?days=${days}">App Store only</a> (now including TestFlight and test builds)` : `<a href="?days=${days}&all=1">include TestFlight and test builds</a>`} · times in UTC</p>
<div class="cards">
<div class="card"><b>${num(t.people)}</b><span>people used the app</span></div>
<div class="card"><b>${num(t.new_people)}</b><span>new installs</span></div>
<div class="card"><b>${num(t.sessions)}</b><span>visits (app opens)</span></div>
<div class="card"><b>${mins(t.avg_secs)}</b><span>average visit</span></div>
<div class="card"><b>${t.total_secs ? (t.total_secs / 3600).toFixed(1) + " hrs" : "–"}</b><span>total time in the app</span></div>
<div class="card"><b>${num(t.opens)}</b><span>shows opened</span></div>
<div class="card"><b>${num(t.tickets)}</b><span>ticket taps (sent to ticket sites)</span></div>
<div class="card"><b>${num(t.ticket_people)}</b><span>people who tapped tickets (${pct(t.ticket_people, t.people)})</span></div>
<div class="card"><b>${pct(t.tickets, t.opens)}</b><span>of opened shows led to a ticket tap</span></div>
<div class="card"><b>${pct(r.week1, r.old_enough)}</b><span>new people who came back in their first week${r.old_enough ? ` (${num(r.old_enough)} people)` : ""}</span></div>
</div>
${table("Day by day", daily, [["day", "Day"], ["people", "People"], ["new_people", "New"], ["sessions", "Visits"], ["avg_secs", "Avg visit", v => mins(v)], ["opens", "Shows opened"], ["tickets", "Ticket taps"]])}
<div class="grid">
${table("Ticket taps by ticket site", hosts, [["label", "Site"], ["n", "Taps"], ["people", "People"]])}
${table("Ticket taps by kind of show", ticketKinds, [["label", "Kind"], ["n", "Taps"], ["opens", "Opened"], ["opens", "Tap rate", (v, row) => pct(row.n, v)]])}
${table("Ticket taps by city", ticketCities, [["label", "City"], ["n", "Taps"], ["people", "People"]])}
${table("Ticket taps by venue", ticketVenues, [["label", "Venue"], ["n", "Taps"], ["region", "City"]])}
</div>
${table("Shows with the most ticket taps", ticketShows, [["label", "Show"], ["n", "Taps"], ["region", "City"]])}
<div class="grid">
${table("Everything people do", actions, [["label", "Action"], ["n", "Times"], ["people", "People"]], "What each action means is listed at the bottom.")}
${table("Cities browsed", cities, [["label", "City"], ["people", "People"], ["n", "Actions"]])}
${table("Tabs", tabs, [["label", "Tab"], ["n", "Times"], ["people", "People"]])}
${table("Other links tapped", links, [["label", "Kind"], ["n", "Times"], ["people", "People"]])}
${table("Searches", searches, [["label", "Search"], ["people", "People"], ["n", "Times"]])}
${table("When people open the app (their local time)", hours, [["label", "Hour", v => hourName(v)], ["n", "Visits"]])}
</div>
<section><h2>Coming back</h2><p class="muted">Of the ${num(r.cohort)} people whose first visit was in this period: ${num(r.week1)} came back within 6 days, and ${num(r.later)} came back a week or more later. Only people who installed at least a week ago count toward the first-week rate on top.</p></section>
<section><h2>What the actions mean</h2><p class="muted">
first_open: first launch after install · session_start / session_end: opening and leaving the app (visit length) ·
tab: switching tabs · city: switching cities · day / calendar_date: picking a day on the strip or calendar · range: Day/Week/All switch ·
category: kind-of-show chips · search: a search (after a pause in typing) · event_open: opening a show ·
ticket: the Get Tickets button · link: venue website, directions, artist pages, music and comedy services ·
share: share button · calendar_add: added to a calendar · save / unsave: hearting a show ·
follow_venue, follow_artist, hide_artist: follows and hides · venue_open: opening a venue ·
intro_page / intro_done: the first-launch tour · setup_done: finished setup · alerts: alert permission answer ·
alert_opened: opened from an alert · music_connect: connected Spotify or Apple Music ·
feedback_sent / listing_request: forms sent.</p></section>
</body></html>`;
  return new Response(html, { headers: { "Content-Type": "text/html; charset=utf-8", "Cache-Control": "no-store", "X-Robots-Tag": "noindex" } });
}
