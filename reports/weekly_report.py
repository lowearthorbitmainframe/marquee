"""Emails the weekly Scenester report: problems, what people sent in, and the week's numbers.

Runs on GitHub every Monday (.github/workflows/weekly-report.yml), for the seven days that
ended at midnight, Los Angeles time. It only reads: nothing in the database, CloudKit or the
listings is changed, so it doesn't get in the way of the daily check on the owner's Mac.

This repository and its logs are public. Print only which parts worked, never what's in them.

    python3 weekly_report.py --preview report.html    # write the email to a file, send nothing
    python3 weekly_report.py                          # send it

Settings come from environment variables. A part whose settings are missing is left out, and
the email says so.
    REPORT_TO, RESEND_API_KEY                         where to send it, and the mail service
    CLOUDFLARE_ACCOUNT_ID, CLOUDFLARE_API_TOKEN       sign-ups, listing requests, app usage
    CK_CONTAINER, CK_KEY_ID, CK_PRIVATE_KEY           suggestions and feedback from the app
    GITHUB_REPOSITORY, GITHUB_TOKEN                   refresh runs, and last week's listings
"""
import argparse
import base64
import hashlib
import html
import json
import os
import re
import subprocess
import sys
import tempfile
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
LA = ZoneInfo("America/Los_Angeles")
DATABASE = "77917db2-e596-42f4-abd0-c7b0cb9fb557"  # scenester-venues, as in site/wrangler.toml
APP_ID = "6832085747"
SENDER = "Scenester Report <reports@heyscenester.app>"
REMOVAL_HOURS = 48     # what the app promises venues
STALE_HOURS = 36       # every city refreshes at least twice a day
BIG_DROP = 0.25        # a city losing this share of its shows in a week is worth a look
ACTIONS = "https://github.com/%s/actions"


class NotConnected(Exception):
    """The settings this part needs aren't there."""


def setting(*names):
    values = [os.environ.get(name, "").strip() for name in names]
    if not all(values):
        raise NotConnected
    return values


def fetch_json(url, data=None, headers=None):
    body = json.dumps(data).encode() if data is not None else None
    request = urllib.request.Request(url, data=body, headers=dict(
        {"Content-Type": "application/json", "User-Agent": "scenester-report/1.0"}, **(headers or {})))
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.load(response)


# Where the information comes from

def d1(sql, *params):
    account, token = setting("CLOUDFLARE_ACCOUNT_ID", "CLOUDFLARE_API_TOKEN")
    reply = fetch_json(
        "https://api.cloudflare.com/client/v4/accounts/%s/d1/database/%s/query" % (account, DATABASE),
        {"sql": sql, "params": list(params)}, {"Authorization": "Bearer " + token})
    if not reply.get("success"):
        raise RuntimeError("D1 query failed")
    return reply["result"][0]["results"]


def cloudkit_records():
    """Every VenueSuggestion record. Feedback uses the same record, with a "feedback-" kind."""
    container, key_id, key = setting("CK_CONTAINER", "CK_KEY_ID", "CK_PRIVATE_KEY")
    path = "/database/1/%s/production/public/records/query" % container
    records, marker = [], None
    with tempfile.TemporaryDirectory() as folder:
        key_file = os.path.join(folder, "key.pem")
        with open(os.open(key_file, os.O_WRONLY | os.O_CREAT, 0o600), "w") as f:
            f.write(key + "\n")
        while True:
            body = {"query": {"recordType": "VenueSuggestion"}, "resultsLimit": 200}
            if marker:
                body["continuationMarker"] = marker
            date = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            digest = base64.b64encode(hashlib.sha256(json.dumps(body).encode()).digest()).decode()
            signature = subprocess.run(["openssl", "dgst", "-sha256", "-sign", key_file],
                                       input=("%s:%s:%s" % (date, digest, path)).encode(),
                                       capture_output=True, check=True).stdout
            reply = fetch_json("https://api.apple-cloudkit.com" + path, body, {
                "X-Apple-CloudKit-Request-KeyID": key_id,
                "X-Apple-CloudKit-Request-ISO8601Date": date,
                "X-Apple-CloudKit-Request-SignatureV1": base64.b64encode(signature).decode()})
            for record in reply.get("records", []):
                item = {name: field.get("value") or "" for name, field in record.get("fields", {}).items()}
                stamp = (record.get("created") or {}).get("timestamp") or 0
                item["created"] = datetime.fromtimestamp(stamp / 1000, timezone.utc)
                records.append(item)
            marker = reply.get("continuationMarker")
            if not marker:
                return sorted(records, key=lambda r: r["created"])


def github(path, **query):
    repo, token = setting("GITHUB_REPOSITORY", "GITHUB_TOKEN")
    url = "https://api.github.com/repos/%s/%s?%s" % (repo, path, urllib.parse.urlencode(query))
    return fetch_json(url, headers={"Authorization": "Bearer " + token})


def summarize(feed):
    """The few facts the report needs from one city's listings."""
    return {"name": feed["city"]["name"], "generated": datetime.fromisoformat(feed["generatedAt"]),
            "venues": {v["id"]: v["name"] for v in feed["venues"]}, "shows": len(feed["events"]),
            "sources": {s["source"] for s in feed["sources"]},
            "failed": {s["source"]: s for s in feed["sources"] if not s["ok"]}}


def listings_now():
    regions = json.loads((ROOT / "data" / "regions.json").read_text())
    return {r["id"]: summarize(json.loads((ROOT / "data" / (r["id"] + ".json")).read_text())) for r in regions}


def listings_at(when):
    """The listings as they stood at an earlier time, from the repository's history."""
    commits = github("commits", until=iso(when), per_page=1)
    sha = commits[0]["sha"]
    git = lambda *args: subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, check=True).stdout
    git("fetch", "--quiet", "--depth=1", "origin", sha)
    regions = json.loads(git("show", sha + ":data/regions.json"))
    return {r["id"]: summarize(json.loads(git("show", "%s:data/%s.json" % (sha, r["id"])))) for r in regions}


def refresh_runs(start, end):
    """The week's listings refreshes, plus the newest run of each kind."""
    runs, page = [], 1
    while True:
        batch = github("actions/runs", created="%s..%s" % (iso(start), iso(end)), per_page=100, page=page)["workflow_runs"]
        runs += batch
        if len(batch) < 100:
            break
        page += 1
    return [r for r in runs if r["name"].startswith("Refresh listings")]


def app_store():
    """The public App Store page: live version, rating and written reviews (US store)."""
    result = fetch_json("https://itunes.apple.com/lookup?id=" + APP_ID)["results"][0]
    feed = fetch_json("https://itunes.apple.com/us/rss/customerreviews/id=%s/sortBy=mostRecent/json" % APP_ID)["feed"]
    entries = feed.get("entry") or []
    entries = [entries] if isinstance(entries, dict) else entries
    reviews = [{"when": datetime.fromisoformat(e["updated"]["label"]), "stars": e["im:rating"]["label"],
                "title": e["title"]["label"], "text": e["content"]["label"]} for e in entries if "im:rating" in e]
    return {"version": result["version"], "rating": result.get("averageUserRating") or 0,
            "ratings": result.get("userRatingCount") or 0, "reviews": reviews}


# Putting the report together

def iso(when):
    return when.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")


def number(value):
    return "{:,}".format(int(value or 0))


def change(now, before):
    now, before = now or 0, before or 0
    if now == before:
        return "same as last week"
    return "%s %s from %s" % ("up" if now > before else "down", number(abs(now - before)), number(before))


def minutes(seconds):
    if seconds is None:
        return "none"
    return "%d sec" % round(seconds) if seconds < 60 else "%.1f min" % (seconds / 60)


def day(when):
    return when.astimezone(LA).strftime("%a %b %-d")


def joined(*parts):
    return " · ".join(str(p).strip() for p in parts if p and str(p).strip())


def plural(count, word):
    return "%s %s%s" % (number(count), word, "" if count == 1 else "s")


def reason(error):
    """A scraper error in plain words."""
    code = re.match(r"HTTP Error (\d+)", error or "")
    if error == "no events found":
        return "no shows found"
    if code:
        kind = {"403": "the site refused us", "404": "the page is gone"}.get(code[1])
        return "%s (%s)" % (kind or ("the site is down" if code[1][0] == "5" else "the site answered with an error"), code[1])
    if "certificate" in (error or ""):
        return "the site's security certificate is broken"
    if "urlopen" in (error or "") or "timed out" in (error or ""):
        return "the site didn't answer"
    return "the page couldn't be read, its layout may have changed"


USAGE = """SELECT COUNT(DISTINCT install) AS people, SUM(name = 'first_open') AS new_people,
  SUM(name = 'session_start') AS visits,
  AVG(CASE WHEN name = 'session_end' THEN CAST(json_extract(props, '$.secs') AS REAL) END) AS avg_secs,
  SUM(name = 'event_open') AS opens, SUM(name = 'save') AS saves, SUM(name = 'ticket') AS tickets
FROM events WHERE ts >= ?1 AND ts < ?2 AND build = 'store'"""
TOP = """SELECT %s AS label, COUNT(DISTINCT install) AS people, COUNT(*) AS times FROM events
WHERE ts >= ?1 AND ts < ?2 AND build = 'store' AND %s GROUP BY label HAVING label IS NOT NULL
ORDER BY %s DESC, label LIMIT 5"""


class Report:
    def __init__(self, start, end, now):
        self.start, self.end, self.now = start, end, now
        self.attention = []      # one-line problems, shown first
        self.sections = []       # (title, [(heading, detail)])
        self.gaps = []           # parts that couldn't be read
        self.unconnected = []    # parts still waiting for their settings
        self.feeds = None

    def in_week(self, when):
        return self.start <= when < self.end

    def part(self, name, build):
        """Runs one part. A failure is noted in the email and doesn't stop the others."""
        try:
            build()
            print("%s: ok" % name)
        except NotConnected:
            self.unconnected.append(name)
            print("%s: not connected" % name)
        except Exception as error:
            code = " (error %s)" % error.code if isinstance(error, urllib.error.HTTPError) else ""
            self.gaps.append("Couldn't be read this week: %s%s" % (name, code))
            # Only the kind of error: its message could quote someone's private details.
            print("%s: failed, %s%s" % (name, type(error).__name__, code))

    def listings(self):
        feeds = self.feeds = listings_now()
        before = None
        try:
            before = listings_at(self.start)
        except Exception as error:
            self.gaps.append("Last week's listings couldn't be read, so there's no comparison.")
            print("last week's listings: failed, %s" % type(error).__name__)

        for feed in feeds.values():
            hours = (self.now - feed["generated"]).total_seconds() / 3600
            if hours > STALE_HOURS:
                self.attention.append("%s listings haven't refreshed for %d hours." % (feed["name"], hours))
        for key, feed in feeds.items():
            old = (before or {}).get(key)
            if old and old["shows"] and feed["shows"] < old["shows"] * (1 - BIG_DROP):
                self.attention.append("%s dropped from %s to %s shows." % (feed["name"], number(old["shows"]), number(feed["shows"])))

        total = lambda data, count: sum(count(f) for f in data.values())
        venues, shows = (lambda f: len(f["venues"])), (lambda f: f["shows"])
        note = lambda count: change(total(feeds, count), total(before, count)) if before else ""
        rows = [("%s cities" % number(len(feeds)), change(len(feeds), len(before)) if before else ""),
                ("%s venues" % number(total(feeds, venues)), note(venues)),
                ("%s shows" % number(total(feeds, shows)), note(shows))]
        if before:
            added = [f["name"] for key, f in feeds.items() if key not in before]
            if added:
                rows.append(("New cities", ", ".join(added)))
        self.sections.append(("Listings", rows))

        new, ongoing = [], []
        for key, feed in feeds.items():
            for source, status in feed["failed"].items():
                kept = status.get("keptFromLastRun") or 0
                row = ("%s, %s" % (source, feed["name"]),
                       joined(reason(status.get("error")),
                              "still showing %s from before" % plural(kept, "show") if kept else "nothing listed"))
                old = (before or {}).get(key) or {"sources": (), "failed": {}}
                if before and source not in old["sources"]:
                    row = (row[0], joined("added this week", row[1]))
                (ongoing if source in old["failed"] else new).append(row)
        if new:
            self.attention.append("%s started failing this week." % plural(len(new), "venue source") if before
                                  else "%s not working." % plural(len(new), "venue source"))
            self.sections.append(("Venue sources that started failing" if before else "Venue sources not working", new))
        if ongoing:
            self.sections.append(("Venue sources still failing", ongoing))

    def refreshes(self):
        runs = refresh_runs(self.start, self.now)
        week = [r for r in runs if self.in_week(datetime.fromisoformat(r["created_at"]))]
        done = [r for r in week if r["status"] == "completed"]
        bad = [r for r in done if r["conclusion"] not in ("success", "skipped")]
        if bad:
            self.attention.append("%s of %s listings refreshes failed. See %s" % (
                number(len(bad)), number(len(done)), ACTIONS % os.environ["GITHUB_REPOSITORY"]))
        if not week:
            self.attention.append("No listings refresh ran all week.")
        self.sections.append(("Listings refreshes", [
            ("%s of %s finished without errors" % (number(len(done) - len(bad)), number(len(done))),
             joined(*sorted({"%s on %s" % (r["name"], day(datetime.fromisoformat(r["created_at"]))) for r in bad})))]))

    def listing_requests(self):
        rows = d1("SELECT created, kind, venue, venue_id, region, name, role, email, details "
                  "FROM listing_requests ORDER BY created")
        shown = []
        for row in rows:
            created = datetime.fromisoformat(row["created"])
            venues = ((self.feeds or {}).get(row["region"]) or {"venues": {}})["venues"]
            listed = row["venue_id"] in venues or row["venue"].lower() in {n.lower() for n in venues.values()}
            hours = (self.now - created).total_seconds() / 3600
            late = row["kind"] == "remove" and listed and hours > REMOVAL_HOURS
            if late:
                self.attention.append("%s asked to be removed on %s and is still listed. The promise is %d hours." % (
                    row["venue"], day(created), REMOVAL_HOURS))
            if late or created >= self.start:
                state = ""
                if row["kind"] == "remove" and self.feeds:
                    state = "still listed" if listed else "no longer listed"
                shown.append(("%s: %s" % ("Remove" if row["kind"] == "remove" else "Change", row["venue"]),
                              joined(day(created), state, row["name"], row["role"], row["email"], row["details"])))
        self.sections.append(("Change or remove requests", shown or [("None this week", "")]))

    def signups(self):
        rows = d1("SELECT created, venue, region, website, contact_name, contact_email, email_verified_at, status, review_notes "
                  "FROM submissions WHERE created >= ?1 OR status = 'new' ORDER BY created", iso(self.start))
        shown = []
        for row in rows:
            state = row["review_notes"] or ("waiting to be checked" if row["email_verified_at"] else "email not confirmed yet")
            shown.append(("%s, %s" % (row["venue"], row["region"]),
                          joined(day(datetime.fromisoformat(row["created"])), state, row["website"],
                                 row["contact_name"], row["contact_email"])))
        self.sections.append(("Venues that signed up", shown or [("None this week", "")]))

    def app_messages(self):
        week = [r for r in cloudkit_records() if r["created"] >= self.start]
        groups = {"Problems reported": [], "Ideas": [], "Venues suggested": []}
        for r in week:
            kind = r.get("kind", "")
            detail = joined(day(r["created"]), r.get("note"), r.get("area"), r.get("regionId"), r.get("website"))
            title = {"feedback-problem": "Problems reported", "feedback-idea": "Ideas"}.get(kind, "Venues suggested")
            groups[title].append((r.get("name", ""), detail))
        if groups["Problems reported"]:
            self.attention.append("%s reported from the app." % plural(len(groups["Problems reported"]), "problem"))
        for title, rows in groups.items():
            self.sections.append((title, rows or [("None this week", "")]))

    def usage(self):
        week = iso(self.start), iso(self.end)
        now = d1(USAGE, *week)[0]
        before = d1(USAGE, iso(self.start - timedelta(days=7)), iso(self.start))[0]
        rows = [("%s: %s" % (label, number(now[key])), change(now[key], before[key])) for key, label in [
            ("people", "People who used the app"), ("new_people", "New installs"), ("visits", "Visits"),
            ("opens", "Shows opened"), ("saves", "Shows saved"), ("tickets", "Ticket taps")]]
        rows.insert(3, ("Average visit: %s" % minutes(now["avg_secs"]), "%s last week" % minutes(before["avg_secs"])))
        prop = lambda name: "json_extract(props, '$.%s')" % name
        names = {key: feed["name"] for key, feed in (self.feeds or {}).items()}
        for title, label, where, order in [
                ("Top cities", "region", "region IS NOT NULL", "people"),
                ("Top shows by ticket taps", prop("title"), "name = 'ticket'", "times"),
                ("Top venues by ticket taps", prop("venue"), "name = 'ticket'", "times"),
                ("Top searches", prop("q"), "name = 'search'", "people")]:
            top = d1(TOP % (label, where, order), *week)
            if top:
                rows.append((title, ", ".join("%s (%s)" % (names.get(t["label"], t["label"]), number(t[order])) for t in top)))
        self.sections.append(("App use", rows))

    def store(self):
        info = app_store()
        rating = "%.1f stars from %s" % (info["rating"], plural(info["ratings"], "rating")) if info["ratings"] else "No ratings yet"
        rows = [("Version %s is live" % info["version"], rating)]
        rows += [("%s stars: %s" % (r["stars"], r["title"]), joined(day(r["when"]), r["text"]))
                 for r in info["reviews"] if r["when"] >= self.start]
        self.sections.append(("App Store (US)", rows))

    def build(self):
        self.part("Listings", self.listings)
        self.part("Listings refreshes", self.refreshes)
        self.part("Listing requests", self.listing_requests)
        self.part("Venue sign-ups", self.signups)
        self.part("Suggestions and feedback from the app", self.app_messages)
        self.part("App use", self.usage)
        self.part("App Store", self.store)
        order = ["Problems reported", "Change or remove requests", "Ideas", "Venues suggested", "Venues that signed up",
                 "App use", "App Store (US)", "Listings", "Listings refreshes"]
        self.sections.sort(key=lambda s: order.index(s[0]) if s[0] in order else len(order))
        return self

    @property
    def dates(self):
        return "%s to %s" % (self.start.astimezone(LA).strftime("%b %-d"),
                             (self.end - timedelta(seconds=1)).astimezone(LA).strftime("%b %-d"))

    @property
    def subject(self):
        count = len(self.attention)
        return "Scenester weekly, %s: %s" % (self.dates, "nothing urgent" if not count else
                                             "1 thing to look at" if count == 1 else "%d things to look at" % count)

    def blocks(self):
        needs = [(line, "") for line in self.attention] or [("Nothing urgent this week", "")]
        yield "Needs a look", needs
        gaps = [(line, "") for line in self.gaps]
        if self.unconnected:
            gaps.append(("Not connected yet: " + ", ".join(self.unconnected), ""))
        if gaps:
            yield "Missing from this report", gaps
        yield from self.sections

    def text(self):
        out = ["Scenester weekly report, " + self.dates]
        for title, rows in self.blocks():
            out += ["", title.upper()] + ["- " + (name + ": " + detail if detail else name) for name, detail in rows]
        return "\n".join(out) + "\n"

    def html(self):
        # Names and messages come from strangers, so everything is escaped.
        esc = lambda value: html.escape(str(value)).replace("\n", "<br>")
        out = ['<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"></head>'
               '<body style="margin:0;background:#ffffff"><div style="max-width:620px;margin:0 auto;padding:24px 20px;'
               'font:15px/1.5 -apple-system,Segoe UI,Helvetica,Arial,sans-serif;color:#1c1c1c">'
               '<h1 style="font-size:22px;margin:0">Scenester weekly report</h1>'
               '<p style="margin:2px 0 0;color:#666666">%s</p>' % esc(self.dates)]
        for title, rows in self.blocks():
            out.append('<h2 style="font-size:16px;margin:26px 0 4px;padding-bottom:4px;border-bottom:1px solid #dddddd">%s</h2>' % esc(title))
            for name, detail in rows:
                extra = '<br><span style="color:#666666;font-size:14px">%s</span>' % esc(detail) if detail else ""
                out.append('<p style="margin:8px 0;overflow-wrap:anywhere">%s%s</p>' % (esc(name), extra))
        out.append("</div></body></html>")
        return "\n".join(out)


def week_ending(now):
    """The seven days up to the last midnight in Los Angeles."""
    end = now.astimezone(LA).replace(hour=0, minute=0, second=0, microsecond=0)
    return end - timedelta(days=7), end


def send(report):
    to, key = setting("REPORT_TO", "RESEND_API_KEY")
    fetch_json("https://api.resend.com/emails", {
        "from": SENDER, "to": [a.strip() for a in to.split(",") if a.strip()],
        "subject": report.subject, "html": report.html(), "text": report.text(),
    }, {"Authorization": "Bearer " + key})


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--preview", metavar="FILE", help="write the email here instead of sending it")
    args = parser.parse_args()
    now = datetime.now(timezone.utc)
    report = Report(*week_ending(now), now).build()
    if args.preview:
        Path(args.preview).write_text(report.html())
        print("Preview written; nothing was sent.")
        return 0
    try:
        send(report)
    except NotConnected:
        print("Not sent: REPORT_TO and RESEND_API_KEY are needed.")
        return 1
    except urllib.error.HTTPError as error:
        print("Not sent: the mail service answered %s." % error.code)
        return 1
    print("Report sent.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
