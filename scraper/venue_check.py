#!/usr/bin/env python3
"""Checks that what the app says about each venue is still true. Runs monthly on GitHub.

    python3 venue_check.py --out DIR              # every venue kept by hand in venues.py
    python3 venue_check.py --out DIR --offline    # only the checks that need no websites
    python3 venue_check.py --out DIR --city seattle

Venues that come from Ticketmaster and similar feeds get their name and address again on
every refresh, so only their duplicates and map points are checked. The venues typed into
venues.py never change by themselves, so each one's website is read and compared.

Nothing is corrected automatically. DIR gets report.md to read and report.json, which the
next run compares against to tell new problems from ones already reported.
"""
import argparse
import gzip
import html
import json
import re
import socket
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import urllib.robotparser
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

from adapters import within
from scrape import DATA_DIR, load_json, source_label
from venues import CITIES

USER_AGENT = "VenueCheck/1.0"
PAUSE = 2             # seconds between two requests to one website
MAX_BYTES = 3_000_000
FAR_MILES = 120       # farther than this from its city's center, a map point is wrong
STALE_HOURS = 48

KINDS = [  # in the order the report lists them
    ("closed", "May have closed"),
    ("website-gone", "Website is gone"),
    ("moved", "May have moved"),
    ("address", "Address doesn't match the venue's website"),
    ("website-moved", "Website has a new address"),
    ("listings", "Listings have stopped working"),
    ("stale", "City has stopped refreshing"),
    ("map", "Map point is in the wrong place"),
    ("duplicate", "Listed twice"),
    ("incomplete", "No address in the app"),
]

CLOSED = re.compile(
    r"permanently closed|closed permanently|closed (?:its|our|their) doors|"
    r"(?:we|venue|theat(?:er|re)|club|bar) (?:have|has|is|are) (?:now |officially |sadly )?closed (?:for good|forever|after)|"
    r"ceased operations|no longer in (?:business|operation)", re.I)
MOVED = re.compile(
    r"\bwe(?:'|’)?(?:ve| have| are| re|'re|’re) (?:now )?(?:moved|moving|relocat\w+)\b|"
    r"\bhas (?:moved|relocated) to\b|\bour new (?:location|home) (?:at|is|in)\b", re.I)
PARKED = re.compile(
    r"domain (?:name )?(?:is|may be) (?:available )?for sale|buy this domain|this domain (?:has expired|is parked)|"
    r"sedoparking|hugedomains\.com|parkingcrew|account (?:has been )?suspended", re.I)
# Words that vary between two spellings of one street.
STREET_WORDS = {
    "north": "n", "south": "s", "east": "e", "west": "w", "northeast": "ne", "northwest": "nw",
    "southeast": "se", "southwest": "sw", "street": "st", "avenue": "ave", "av": "ave", "boulevard": "blvd",
    "road": "rd", "drive": "dr", "place": "pl", "lane": "ln", "highway": "hwy", "parkway": "pkwy",
    "court": "ct", "square": "sq", "first": "1st", "second": "2nd", "third": "3rd", "fourth": "4th",
    "fifth": "5th", "sixth": "6th", "seventh": "7th", "eighth": "8th", "ninth": "9th", "tenth": "10th",
    "saint": "st",
}
MINOR_WORDS = {"n", "s", "e", "w", "ne", "nw", "se", "sw", "st", "ave", "blvd", "rd", "dr", "pl", "ln", "hwy",
               "pkwy", "ct", "sq", "the", "way"}
PAGE_ADDRESS = re.compile(
    r"\b(\d{1,5}[A-Za-z]?(?:-\d+)? (?:[A-Z0-9][\w.'’]*[ ,]+){1,6}?(?:[A-Z][\w.']*[ ,]+){1,3}[A-Z]{2}\.?,? \d{5})\b")
CONTACT_LINK = re.compile(r"contact|visit|location|direction|about|find-us|info", re.I)


def words(text):
    parts = re.findall(r"[a-z0-9]+", (text or "").lower().replace("'", "").replace("’", ""))
    # "NW 83rd Ave" and "NW 83 Avenue" are one street.
    return [re.sub(r"^(\d+)(?:st|nd|rd|th)$", r"\1", STREET_WORDS.get(w, w)) for w in parts]


def street_key(address):
    """(house number, first telling street word): '315 N 36th St, Seattle' -> ('315', '36')."""
    parts = words((address or "").split(",")[0])
    if not parts or not parts[0][0].isdigit():
        return None
    named = [w for w in parts[1:] if w not in MINOR_WORDS]
    return (parts[0], (named or parts[1:] or [""])[0])


def mentions(text_words, key):
    """Whether the house number is followed closely by the street's name."""
    number, street = key
    return any(w == number and street in text_words[i + 1:i + 5] for i, w in enumerate(text_words))


def visible_text(page):
    page = re.sub(r"<(script|style|noscript|svg)\b.*?</\1>|<!--.*?-->", " ", page, flags=re.S | re.I)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", page)))


def json_ld_streets(page):
    """Street addresses the site gives for itself, leaving out those of its events."""
    found = []

    def walk(node):
        if isinstance(node, list):
            for item in node:
                walk(item)
        elif isinstance(node, dict):
            if "Event" in str(node.get("@type")):
                return
            if isinstance(node.get("streetAddress"), str):
                found.append(html.unescape(node["streetAddress"]))
            for value in node.values():
                walk(value)

    for block in re.findall(r"<script[^>]*ld\+json[^>]*>(.*?)</script>", page, re.S | re.I):
        try:
            walk(json.loads(block, strict=False))
        except ValueError:
            continue
    return found


def compare_address(address, pages):
    """('match' | 'differs' | 'unknown', the site's address). A site that names several
    places (a chain, or a list of partner venues) proves nothing unless ours is one of them."""
    key = street_key(address)
    if not key:
        return "unknown", None
    others = {}
    for page in pages:
        streets = json_ld_streets(page)
        text = visible_text(page)
        if mentions(words(text), key) or any(street_key(s) == key for s in streets):
            return "match", None
        for found in streets + PAGE_ADDRESS.findall(text):
            # The same house number is one building under another street name (SE 39th Ave
            # became César E. Chávez Blvd).
            if street_key(found) and street_key(found)[0] != key[0]:
                others.setdefault(street_key(found), found.strip())
    if len(others) == 1:
        return "differs", next(iter(others.values()))
    return "unknown", None


def snippet(pattern, text):
    match = pattern.search(text)
    if not match:
        return None
    return text[max(0, match.start() - 70):match.end() + 70].strip()


def site_name(url):
    host = (urllib.parse.urlparse(url).hostname or "").lower()
    return ".".join(host.split(".")[-2:])


class Refused(Exception):
    """robots.txt asks automated readers to stay away."""


class Web:
    """Reads pages politely: robots.txt first, one request at a time per website, and no
    second try when a site refuses."""

    def __init__(self, pause=PAUSE):
        self.pause = pause
        self.robots = {}
        self.locks = defaultdict(threading.Lock)
        self.guard = threading.Lock()

    def _open(self, url):
        request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept-Encoding": "gzip"})
        with urllib.request.urlopen(request, timeout=25) as response:
            body = response.read(MAX_BYTES)
            if response.headers.get("Content-Encoding") == "gzip":
                body = gzip.decompress(body)
            return response.geturl(), body.decode("utf-8", "ignore")

    def _allowed(self, url):
        parts = urllib.parse.urlsplit(url)
        root = "%s://%s" % (parts.scheme, parts.netloc)
        if root not in self.robots:
            rules = urllib.robotparser.RobotFileParser()
            try:
                rules.parse(self._open(root + "/robots.txt")[1].splitlines())
            except urllib.error.HTTPError as error:
                if error.code in (401, 403, 429) or error.code >= 500:
                    raise
                rules.allow_all = True  # no robots.txt
            self.robots[root] = rules
            time.sleep(self.pause)
        return self.robots[root].can_fetch(USER_AGENT, url)

    def get(self, url):
        """(final address, page)"""
        with self.guard:
            lock = self.locks[urllib.parse.urlsplit(url).netloc]
        with lock:
            if not self._allowed(url):
                raise Refused()
            try:
                return self._open(url)
            finally:
                time.sleep(self.pause)


def is_missing_host(error):
    reason = getattr(error, "reason", error)
    return isinstance(reason, socket.gaierror) and reason.errno in (socket.EAI_NONAME, getattr(socket, "EAI_NODATA", -5))


def check_site(venue, web):
    """(findings, result) for one venue's website. Result is 'confirmed' when the address is
    on the site, 'read' when the site gives no address to compare, or why it wasn't read."""
    url = venue["url"]
    try:
        final, page = web.get(url)
    except Refused:
        return [], "robots.txt asks us not to read it"
    except urllib.error.HTTPError as error:
        if error.code in (404, 410):
            return [("website-gone", "%s says page not found (%d)" % (url, error.code))], "gone"
        return [], "site answered %d" % error.code
    except Exception as error:
        if is_missing_host(error):
            return [("website-gone", "%s no longer exists" % url)], "gone"
        return [], "no answer (%s)" % type(getattr(error, "reason", None) or error).__name__

    text = visible_text(page)
    if PARKED.search(page):
        return [("website-gone", "%s now shows a parked or suspended page" % final)], "gone"
    findings = []
    if site_name(final) != site_name(url):
        findings.append(("website-moved", "%s now goes to %s" % (url, final)))
    pages = [page]
    verdict, theirs = compare_address(venue.get("address"), pages)
    if verdict != "match" and venue.get("address"):
        contact = contact_page(final, page)
        if contact:
            try:
                pages.append(web.get(contact)[1])
                verdict, theirs = compare_address(venue["address"], pages)
            except Exception:
                pass  # The home page was enough to know the venue is there.
    closed, moved = snippet(CLOSED, text), snippet(MOVED, text)
    if closed:
        findings.append(("closed", "Its site says: \"%s\"" % closed))
    if moved:
        findings.append(("moved", "Its site says: \"%s\"" % moved))
    if verdict == "differs":
        findings.append(("address", "App has \"%s\"; site has \"%s\"" % (venue["address"], theirs)))
    return findings, "confirmed" if verdict == "match" else "read"


def contact_page(base, page):
    for href in re.findall(r"<a\b[^>]*?href=[\"']([^\"'#]+)", page, re.I):
        link = urllib.parse.urljoin(base, html.unescape(href.strip()))
        parts = urllib.parse.urlsplit(link)
        if (parts.scheme in ("http", "https") and parts.netloc == urllib.parse.urlsplit(base).netloc
                and CONTACT_LINK.search(parts.path) and link.rstrip("/") != base.rstrip("/")):
            return link
    return None


def same_name(first, second):
    """Two spellings of one venue ("Broadway Theatre", "Broadway Theatre - New York"), as
    opposed to two rooms in one building."""
    skip = {"the", "at", "and", "of", "theatre", "theater", "venue"}
    a, b = ({w for w in re.findall(r"[a-z0-9]+", n.lower()) if w not in skip} for n in (first, second))
    return a == b and bool(a)


def check_feed(city, feed, now):
    """Findings that come from the listings file alone."""
    findings = []
    if not feed:
        return [(None, "stale", "There is no listings file")]
    age = (now - datetime.fromisoformat(feed["generatedAt"])).total_seconds() / 3600
    if age > STALE_HOURS:
        findings.append((None, "stale", "Last refreshed %s" % feed["generatedAt"][:10]))

    shows = defaultdict(int)
    for event in feed["events"]:
        shows[event["venueId"]] += 1
    names = {v["id"]: v["name"] for v in feed["venues"]}
    venue_of = {source_label(s): s.get("venue") for s in city["sources"]}
    for status in feed["sources"]:
        if not status["ok"]:
            venue = venue_of.get(status["source"])
            left = shows[venue] if venue else status.get("keptFromLastRun", 0)
            findings.append((venue if venue in names else None, "listings", "%s: %s (%d older show%s left)" % (
                status["source"], status["error"], left, "" if left == 1 else "s")))

    by_street = defaultdict(list)
    for venue in feed["venues"]:
        if not venue.get("address"):
            findings.append((venue["id"], "incomplete", "%d upcoming shows" % shows[venue["id"]]))
        if venue.get("lat") is not None and city.get("center") and not within(venue, city["center"], FAR_MILES):
            findings.append((venue["id"], "map", "More than %d miles from %s" % (FAR_MILES, city["name"])))
        if street_key(venue.get("address")):
            by_street[street_key(venue["address"])].append(venue)
    for group in by_street.values():
        for index, venue in enumerate(group):
            twin = next((v for v in group[:index] if same_name(v["name"], venue["name"])), None)
            if twin:
                findings.append((venue["id"], "duplicate", "Same place as \"%s\" (%s), %d and %d shows" % (
                    twin["name"], twin["id"], shows[venue["id"]], shows[twin["id"]])))
    return findings


def run(cities, feeds, previous, now, web=None, workers=12):
    today = now.date().isoformat()
    findings, results, venue_count = [], {}, 0

    def add(city, venue_id, name, kind, detail):
        # A failing source without a single venue of its own is told apart by its label.
        subject = venue_id or (detail.split(":")[0] if kind == "listings" else "")
        findings.append({"id": "/".join(x for x in (city["id"], subject, kind) if x), "city": city["name"],
                         "venue": name, "kind": kind, "detail": detail})

    jobs = []
    for city in cities:
        feed = feeds.get(city["id"])
        names = {v["id"]: v["name"] for v in (feed or {}).get("venues", [])}
        venue_count += len(names)
        for venue_id, kind, detail in check_feed(city, feed, now):
            add(city, venue_id, names.get(venue_id), kind, detail)
        if web:
            jobs += [(city, key, venue) for key, venue in city["venues"].items() if venue.get("url")]
    with ThreadPoolExecutor(workers) as pool:
        for (city, key, venue), (found, result) in zip(jobs, pool.map(lambda j: check_site(j[2], web), jobs)):
            results["%s/%s" % (city["id"], key)] = result
            for kind, detail in found:
                add(city, key, venue["name"], kind, detail)

    before = {f["id"]: f for f in previous.get("open", [])}
    checked_cities = {c["id"] for c in cities}
    unread = {k for k, r in results.items() if r not in ("confirmed", "read", "gone")}
    website_kinds = {"closed", "website-gone", "moved", "address", "website-moved"}
    current = {f["id"]: dict(f, since=before.get(f["id"], {}).get("since", today)) for f in findings}
    fixed = []
    for key, old in before.items():
        if key in current:
            continue
        # A problem isn't over just because this run didn't look at it.
        skipped = key.split("/")[0] not in checked_cities or (
            old["kind"] in website_kinds and (not web or key.rsplit("/", 1)[0] in unread))
        if skipped:
            current[key] = old
        else:
            fixed.append(old)
    order = {kind: i for i, (kind, _) in enumerate(KINDS)}
    return {
        "date": today,
        "venues": venue_count,
        "websites": results,
        "open": sorted(current.values(), key=lambda f: (order[f["kind"]], f["city"], f["venue"] or "")),
        "new": sorted(k for k in current if k not in before),
        "fixed": fixed,
    }


def markdown(report):
    results = list(report["websites"].values())
    new = set(report["new"])
    lines = ["# Venue check, %s" % report["date"], ""]
    lines.append("%d venues in the app. %d websites read; %d of them show the same address as the app. %d could not be read." % (
        report["venues"], sum(r in ("confirmed", "read") for r in results), results.count("confirmed"),
        sum(r not in ("confirmed", "read", "gone") for r in results)))
    lines += ["", "%d new, %d still open from before, %d cleared." % (
        len(new), len(report["open"]) - len(new), len(report["fixed"])), ""]

    def section(title, items, show_since):
        if not items:
            return
        lines.extend(["## " + title, ""])
        for kind, heading in KINDS:
            group = [f for f in items if f["kind"] == kind]
            if group:
                lines.extend(["### %s (%d)" % (heading, len(group)), ""])
                for f in group:
                    since = ", since %s" % f["since"] if show_since else ""
                    who = "%s, %s" % (f["venue"], f["city"]) if f["venue"] else f["city"]
                    # Page text goes in as plain text, never as markup.
                    lines.append("- **%s**%s: %s" % (who, since, re.sub(r"([<>*_`\[\]@|])", r"\\\1", f["detail"])))
                lines.append("")

    section("New", [f for f in report["open"] if f["id"] in new], False)
    section("Still open", [f for f in report["open"] if f["id"] not in new], True)
    section("Cleared since last time", report["fixed"], False)
    unread = sorted((k, r) for k, r in report["websites"].items() if r not in ("confirmed", "read", "gone"))
    if unread:
        lines.extend(["## Websites that could not be read", ""])
        lines.extend("- %s: %s" % item for item in unread)
    return "\n".join(lines).rstrip() + "\n"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True, help="folder for report.md and report.json; its old report.json is compared")
    parser.add_argument("--offline", action="store_true", help="skip the venues' websites")
    parser.add_argument("--city", action="append", help="only check these region ids")
    options = parser.parse_args()
    cities = [c for c in CITIES if (c["id"] in options.city if options.city else c.get("ready", True))]
    feeds = {c["id"]: load_json(DATA_DIR / (c["id"] + ".json"), None) for c in cities}
    options.out.mkdir(parents=True, exist_ok=True)
    state = options.out / "report.json"
    # A report that exists but can't be read should stop the run, not make everything look new.
    previous = json.loads(state.read_text()) if state.exists() else {}
    report = run(cities, feeds, previous, datetime.now(timezone.utc), None if options.offline else Web())
    state.write_text(json.dumps(report, indent=1, ensure_ascii=False))
    text = markdown(report)
    (options.out / "report.md").write_text(text)
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
