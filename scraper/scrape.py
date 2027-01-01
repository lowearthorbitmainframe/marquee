#!/usr/bin/env python3
"""Builds data/<city>.json, the feed the iPhone app reads.

    python3 scrape.py                 # scrape and enrich
    python3 scrape.py --no-enrich     # scrape only
    python3 scrape.py --budget 400    # look up more new artists this run

A site that fails or returns nothing keeps its last good shows, and the failure
is recorded in the feed's `sources` list.
"""
import argparse
import gzip
import hashlib
import json
import os
import re
import string
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import adapters
import enrich as enricher
import links as linker
from titles import artist_key, classify, display_title, is_cancelled, is_sold_out, merge_artists, parse_artists, title_category, VENUE_NIGHTS
from venues import CITIES, MERGED_VENUES, MERGE_VENUES, VENUE_ADDRESSES

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
USER_AGENT = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15"
PAUSE_BETWEEN_SOURCES = 2
# Apple sometimes matches a performer's name to a book author.
# Apple sometimes matches a performer to their book, film or comedy album, which brings a
# genre that isn't music (Peter Hook -> "Biographies & Memoirs"). These are dropped.
# Genres that mean a nightlife event matched the wrong act (see the artist records step).
NOT_CLUB_GENRES = {
    "Country", "Gospel", "Christian", "Christian & Gospel", "Folk", "Rock", "Hard Rock", "Metal", "Hardcore",
    "Jazz", "Vocal Jazz", "Orchestral", "Classical", "Chemistry", "Christmas", "Christmas: Classic",
    "Singer/Songwriter", "Children's Music", "Comedy", "Spoken Word", "Soundtrack", "Easy Listening", "Blues",
    "Chinese Hip-Hop", "Americana", "Bluegrass",
}
NON_MUSIC_GENRES = {
    # Books and audiobooks
    "Graphic Novels", "General Nonfiction for Kids", "Self-Development", "Poetry", "Fiction",
    "Fiction & Literature", "Literary Fiction", "Biographies & Memoirs", "Reference",
    "Small Business & Entrepreneurship", "Business & Personal Finance", "Nonfiction", "History",
    "Mysteries & Thrillers", "Sci-Fi & Fantasy", "Science Fiction & Fantasy", "Romance",
    "Humor", "Religion & Spirituality", "Health, Mind & Body", "Politics & Current Events",
    "Arts & Entertainment", "Comics & Graphic Novels", "Young Adult", "Kids", "Cookbooks, Food & Wine",
    "Travel & Adventure", "Sports & Outdoors", "Lifestyle & Home", "Professional & Technical",
    "Parenting", "Science & Nature", "Computers & Internet", "Mysteries", "Thrillers",
    # Films and TV
    "Action & Adventure", "Drama", "Horror", "Thriller", "Documentary", "Kids & Family",
    "Sci-Fi", "Western", "Independent", "Short Films", "Foreign", "Romantic Comedy",
    "Concert Films", "Music Documentaries", "Special Interest", "Sports",
    # Comedy and spoken word: a comedian's genre isn't a music genre
    "Comedy", "Standup Comedy", "Spoken Word", "Audiobooks",
    # Seasonal tags that were mostly mismatches
    "Holiday",
}
# Apple genres renamed so they don't read as film genres.
GENRE_RENAMES = {"Anime": "J-Pop"}


def fetch(url, redirects=5):
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept-Encoding": "gzip"})
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            body = response.read()
            if response.headers.get("Content-Encoding") == "gzip":
                body = gzip.decompress(body)
    except urllib.error.HTTPError as error:
        # Python 3.9 doesn't follow 308 redirects, which DICE uses.
        location = error.headers.get("Location")
        if error.code == 308 and location and redirects:
            return fetch(urllib.parse.urljoin(url, location), redirects - 1)
        raise
    return body.decode("utf-8", "ignore")


def to_local(value, zone):
    return value.replace(tzinfo=zone) if value.tzinfo is None else value.astimezone(zone)


def event_id(raw, start):
    seed = "%s|%s|%s" % (raw["venue"], start.date().isoformat(), artist_key(raw["title"]))
    return hashlib.sha1(seed.encode()).hexdigest()[:12]


def normalize(raw, zone):
    title = raw.get("title")
    if not title or not raw.get("start"):
        return None
    start = to_local(raw["start"], zone)
    category = raw.get("category") or classify(title)
    # Sources that give a lineup, even an empty one, are trusted over guessing from the title.
    # Film and theater titles are never band names.
    # None means the source had no lineup to give, so the title is read instead.
    if raw.get("artists") is not None:
        artists = merge_artists(raw["artists"])
    else:
        artists = parse_artists(title) if category in ("music", "party", "comedy") else []
    event = {
        "id": event_id(raw, start),
        "venueId": raw["venue"],
        "title": display_title(title),
        "artists": artists,
        "start": start.isoformat(),
        "category": category,
        "soldOut": bool(raw.get("sold_out")) or is_sold_out(title),
        "cancelled": bool(raw.get("cancelled")) or is_cancelled(title),
    }
    # Some sites list only a date, which parses as midnight.
    if (start.hour, start.minute) == (0, 0):
        event["timeTBA"] = True
    if raw.get("doors"):
        event["doors"] = to_local(raw["doors"], zone).isoformat()
    # Museum exhibitions run between two dates; the app shows them as "on view".
    if raw.get("end"):
        # The app reads dates with a time and zone, so an exhibition closes at the end of its last day.
        event["end"] = to_local(datetime.combine(raw["end"], datetime.max.time().replace(microsecond=0)), zone).isoformat()
        event["exhibition"] = True
        event.pop("timeTBA", None)
    for source_key, feed_key in [("ticket_url", "ticketUrl"), ("url", "url"), ("image", "image"),
                                 ("age", "age"), ("price", "price"), ("tour", "tour")]:
        # The app reads these as text, so one odd value must not reach the feed.
        if isinstance(raw.get(source_key), str) and raw[source_key]:
            event[feed_key] = raw[source_key]
    return event


def remove_duplicates(events, fill_only=()):
    """Sources can list the same show. The first source to list it wins.
    Two listings from one source are separate shows, like an early and a late set.
    A `fill_only` source adds shows only on days no other source lists one at that venue,
    for venue sites whose titles don't match Ticketmaster's ("Bethel Music 2027 Tour")."""
    events = list(events)
    taken = {(e["venueId"], e["start"][:10]) for e in events if e.get("source") not in fill_only}
    kept = []
    seen = {}
    for event in events:
        if event.get("source") in fill_only and (event["venueId"], event["start"][:10]) in taken:
            continue
        names = event["artists"] or [event["title"]]
        keys = {(event["venueId"], event["start"][:10], artist_key(name)) for name in names}
        if any(seen.get(key, event.get("source")) != event.get("source") for key in keys):
            continue
        for key in keys:
            seen.setdefault(key, event.get("source"))
        kept.append(event)
    return kept


def merge_venues(events, venues, merged):
    """Files a second listing of one venue under the first. `merged` maps the retired venue id
    to the one that stays. Shows keep their ids, so phones don't take them for new ones; when
    both listings carry a show, one copy stays. `formerIds` names what a venue or show
    replaced, which lets the app move follows and saved shows across."""
    def names(event):
        return {artist_key(n) for n in event["artists"] or [event["title"]]}

    for old, kept in merged.items():
        retired = venues.pop(old, None)
        if not retired:
            continue
        home = venues.setdefault(kept, dict(retired, id=kept))
        for field, value in retired.items():
            home.setdefault(field, value)
        home["formerIds"] = sorted(set(home.get("formerIds", [])) | {old})
        staying = [e for e in events.values() if e["venueId"] == kept]
        for event in [e for e in events.values() if e["venueId"] == old]:
            twin = next((e for e in staying if e["start"] == event["start"] and
                         (not event.get("timeTBA") or names(e) & names(event))), None)
            if not twin:
                twin = next((e for e in staying if e["start"][:10] == event["start"][:10] and names(e) & names(event)
                             and (e.get("timeTBA") or event.get("timeTBA") or e.get("source") != event.get("source"))), None)
            if twin:
                twin["formerIds"] = sorted(set(twin.get("formerIds", [])) | {event["id"]})
                del events[event["id"]]
            else:
                event["venueId"] = kept


def load_json(path, default):
    try:
        return json.loads(path.read_text())
    except (OSError, ValueError):
        return default


def source_label(source):
    return source.get("label") or source.get("venue") or source["url"].split("/")[2]


def scrape_city(city, run_enrich, budget, minutes, link_minutes=0):
    zone = ZoneInfo(city["timezone"])
    today = datetime.now(zone).date()
    feed_path = DATA_DIR / (city["id"] + ".json")
    artist_path = DATA_DIR / "artists.json"
    previous = load_json(feed_path, {"events": [], "venues": {}})

    events = {}
    found_links = {}
    venues = {key: dict(value, id=key) for key, value in city["venues"].items()}
    sources = []

    for source in city["sources"]:
        label = source_label(source)
        adapter = getattr(adapters, source["adapter"])
        status = {"source": label, "adapter": source["adapter"]}
        try:
            raws = adapter(source, fetch, today)
            if source.get("skip"):
                # Bar trivia, tours and private bookings that share a venue's calendar with its shows.
                raws = [r for r in raws if not re.search(source["skip"], r.get("title") or "", re.I)]
            if source.get("trim"):
                # Room tags some venues put in every title ("Colour Revolt [Big Room-Upstairs]").
                for raw in raws:
                    raw["title"] = re.sub(source["trim"], " ", raw.get("title") or "", flags=re.I).strip()
            if source.get("uncaps"):
                # Venues that type every title in capitals ("A VERY POI ROGERS CHRISTMAS!").
                for raw in raws:
                    if (raw.get("title") or "").isupper():
                        raw["title"] = string.capwords(raw["title"].lower())
            for raw in raws:
                guess = raw.pop("category_guess", None)
                raw["category"] = raw.get("category") or source.get("category") or guess
                # A music room's ballet or musical: [[title pattern, category], ...] on the source.
                for pattern, category in source.get("title_categories", []):
                    if re.search(pattern, raw.get("title") or "", re.I):
                        raw["category"] = category
                        break
                # "GenX Takeover Comedy Tour" filed under music or "other" by a ticketing site is
                # comedy. Theater keeps its plays ("O Christmas Tea: A British Comedy").
                if raw["category"] in ("music", "other") and title_category(raw.get("title")) == "comedy":
                    raw["category"] = "comedy"
                night = VENUE_NIGHTS.get((raw.get("venue"), artist_key(raw.get("title") or "")))
                if night:
                    raw["category"] = night
                for name, links in (raw.get("artist_links") or {}).items():
                    found_links.setdefault(name, {}).update(links)
            normalized = [dict(e, source=label) for e in (normalize(r, zone) for r in raws) if e]
            if not normalized:
                raise ValueError("no events found")
            for raw in raws:
                info = raw.get("venue_info")
                if info and raw["venue"] not in venues and info.get("name"):
                    venues[raw["venue"]] = {"id": raw["venue"], "name": info["name"]}
                if raw["venue"] not in venues:
                    continue
                for field in ("address", "neighborhood", "lat", "lon"):
                    if info and info.get(field):
                        venues[raw["venue"]].setdefault(field, info[field])
            for event in normalized:
                # Early and late sets share a title, so tell them apart by time.
                # Other shows keep their plain ID, which the app uses for saved shows.
                clash = events.get(event["id"])
                if clash and clash["start"] != event["start"] and clash.get("source") == event["source"]:
                    event["id"] += "-" + event["start"][11:16].replace(":", "")
                events[event["id"]] = event
            status.update(ok=True, count=len(normalized))
        except adapters.Skip:
            continue
        except Exception as error:  # Keep the last good shows for this source.
            status.update(ok=False, error=str(error)[:200])
            kept = [e for e in previous["events"]
                    if e.get("source") == label or e["venueId"] == source.get("venue")]
            for event in kept:
                events.setdefault(event["id"], event)
            status["keptFromLastRun"] = len(kept)
        sources.append(status)
        print("%-30s %s" % (label, status.get("count", "FAILED: %s" % status.get("error"))))
        time.sleep(PAUSE_BETWEEN_SOURCES)

    for venue_id, address in VENUE_ADDRESSES.get(city["id"], {}).items():
        if venue_id in venues:
            venues[venue_id].setdefault("address", address)

    if MERGE_VENUES:
        merge_venues(events, venues, MERGED_VENUES.get(city["id"], {}))

    # A show is only useful if the app can name where it is.
    unnamed = {e["venueId"] for e in events.values() if e["venueId"] not in venues}
    if unnamed:
        print("dropped shows at unnamed venues: " + ", ".join(sorted(unnamed)))
    events = {k: e for k, e in events.items() if e["venueId"] in venues}

    upcoming = sorted(
        remove_duplicates((e for e in events.values() if max(e["start"][:10], e.get("end", "")[:10]) >= today.isoformat()),
                          {source_label(s) for s in city["sources"] if s.get("fill_only")}),
        key=lambda e: (e["start"][:10], bool(e.get("timeTBA")), e["start"], e["venueId"]),
    )

    cache = load_json(artist_path, {})
    enricher.apply_corrections(cache)
    # Links a source gave for a specific show fill in what MusicBrainz didn't find.
    for name, links in found_links.items():
        record = cache.setdefault(artist_key(name), {"name": name, "checked": "1970-01-01T00:00:00+00:00"})
        record["links"] = dict(links, **(record.get("links") or {}))
    if run_enrich:
        # Only musicians have Apple Music pages and similar artists worth looking up.
        names = [name for event in upcoming if event["category"] in ("music", "party") for name in event["artists"]]
        deadline = time.time() + minutes * 60
        save = lambda: artist_path.write_text(json.dumps(cache, indent=0, sort_keys=True))
        done = enricher.enrich(names, cache, fetch, budget, deadline, save)
        save()
        print("looked up %d new artists; %d cached" % (done, len(cache)))
        if link_minutes:
            # Comedians get links too (podcasts, YouTube), mixed in by how soon they play.
            lineup = [(e["category"], n) for e in upcoming if e["category"] in ("music", "party", "comedy") for n in e["artists"]]
            comedians = {artist_key(n) for c, n in lineup if c == "comedy"}
            checked = linker.add_links([n for _, n in lineup], cache, time.time() + link_minutes * 60, save, comedians)
            save()
            print("checked links for %d artists; %d have links" % (checked, sum(1 for r in cache.values() if r.get("links"))))

    # Only ship artist records this feed actually uses.
    # A club night's name ("Gasolina", "MAURICE") often matches some unrelated small act; a match in a
    # genre no club night plays, with under 1,000 fans, is dropped rather than shown with the wrong
    # link. Well-known acts (Gary Numan at a club) keep theirs.
    music_keys = {artist_key(n) for e in upcoming if e["category"] != "party" for n in e["artists"]}
    used = {}
    for event in upcoming:
        for name in event["artists"]:
            key = artist_key(name)
            record = cache.get(key)
            if record and (record.get("genre") or record.get("related") or record.get("links")):
                used[key] = {k: v for k, v in record.items() if k not in ("checked", "linksChecked", "linksMatch", "linksVersion")}
                genre = used[key].get("genre")
                if (genre in NOT_CLUB_GENRES and key not in music_keys and (used[key].get("fans") or 0) < 1000
                        and not used[key].get("corrected")):
                    del used[key]
                    continue
                if genre in NON_MUSIC_GENRES:
                    del used[key]["genre"]
                elif genre in GENRE_RENAMES:
                    used[key]["genre"] = GENRE_RENAMES[genre]

    feed = {
        "version": 1,
        "city": {"id": city["id"], "name": city["name"], "timezone": city["timezone"]},
        "generatedAt": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "venues": sorted(venues.values(), key=lambda v: v["name"].lower()),
        "artists": used,
        "events": upcoming,
        "sources": sources,
    }
    feed_path.write_text(json.dumps(feed, ensure_ascii=False, separators=(",", ":")))
    failed = [s["source"] for s in sources if not s["ok"]]
    print("%s: %d events, %d venues, %d artists matched, %.0f KB" % (
        city["name"], len(upcoming), len(venues), len(used), feed_path.stat().st_size / 1024))
    if failed:
        print("failed: " + ", ".join(failed))
    return feed


def write_regions():
    # The app reads this to offer a region picker.
    # Area and center let the picker group cities and find the nearest one.
    regions = [{"id": c["id"], "name": c["name"], "area": c.get("area"),
                "lat": (c.get("center") or (None, None))[0], "lon": (c.get("center") or (None, None))[1]} for c in CITIES
               if c.get("ready", True) and (DATA_DIR / (c["id"] + ".json")).exists()]
    (DATA_DIR / "regions.json").write_text(json.dumps(regions, indent=1))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-enrich", action="store_true")
    parser.add_argument("--budget", type=int, default=int(os.environ.get("ENRICH_BUDGET", "150")))
    parser.add_argument("--minutes", type=float, default=15, help="time limit for artist lookups")
    parser.add_argument("--link-minutes", type=float, default=8, help="time limit for website and social lookups")
    parser.add_argument("--city", action="append", help="only scrape these region ids, even ones not marked ready")
    parser.add_argument("--second-run", action="store_true", help="scrape the regions refreshed by the second workflow")
    parser.add_argument("--lookup-limit", type=float, help="minutes into the run after which cities skip artist lookups")
    parser.add_argument("--group", type=int, help="scrape the regions in this refresh group (3: the cities added Dec 2026)")
    options = parser.parse_args()
    DATA_DIR.mkdir(exist_ok=True)
    if options.city:
        cities = [c for c in CITIES if c["id"] in options.city]
    elif options.group:
        cities = [c for c in CITIES if c.get("group") == options.group and c.get("ready", True)]
    elif options.second_run:
        cities = [c for c in CITIES if c.get("second_run") and not c.get("group")]
    else:
        cities = [c for c in CITIES if c.get("ready", True) and not c.get("second_run") and not c.get("group")]
    started = time.time()
    for index, city in enumerate(cities):
        # The first region gets the full lookup time; the rest get a share, so a
        # run fits GitHub's limit. Artist lookups are shared, so they add up.
        share = 1 if index == 0 else 0.3
        # Past the run's lookup limit, the remaining cities still get fresh listings,
        # just no new artist lookups, so the job ends before GitHub's timeout.
        lookups = not options.no_enrich
        if options.lookup_limit and time.time() - started > options.lookup_limit * 60:
            if lookups:
                print("past %g minutes: skipping artist lookups for %s" % (options.lookup_limit, city["name"]))
            lookups = False
        scrape_city(city, lookups, options.budget, options.minutes * share, options.link_minutes * share)
        # Saved after every city, so a run cut short still lists the cities it finished.
        write_regions()
    return 0


if __name__ == "__main__":
    sys.exit(main())
