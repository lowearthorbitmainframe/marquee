"""One function per website layout. Each returns a list of raw event dicts:

    {venue, title, start, doors?, artists?, ticket_url?, url?, image?, age?,
     price?, sold_out?, cancelled?}

`start` and `doors` are naive local datetimes (or timezone-aware ones); scrape.py
normalizes them. Adapters raise on layout changes so the last good data is kept.
"""
import html
import json
import math
import os
import re
import string
import time
import unicodedata
import urllib.parse
import urllib.request
import zoneinfo
from datetime import date, date as date_type, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from titles import clean_text, parse_artists, title_category


LA = ZoneInfo("America/Los_Angeles")


class Skip(Exception):
    """This source isn't configured, which is not a failure."""


# Other spellings of venues, so every source files shows under one venue.
VENUE_ALIASES = {
    "the-dock-at-the-historic-sears-building": "the-dock-at-historic-sears-building",
    "the-greek-theatre": "greek-theatre",
    "greek-theatre-los-angeles": "greek-theatre",
    "the-fonda-theatre": "fonda-theatre",
    "the-roxy-theatre": "the-roxy",
    "roxy-theatre": "the-roxy",
    "the-teragram-ballroom": "teragram-ballroom",
    "whisky-a-go-go-west-hollywood": "whisky-a-go-go",
    "the-whisky-a-go-go": "whisky-a-go-go",
    "wiltern": "the-wiltern",
    "the-troubadour": "troubadour",
    "hollywood-palladium-los-angeles": "hollywood-palladium",
    "lodge-room-highland-park": "lodge-room",
    "the-ford": "the-ford",
    "ford-theatres": "the-ford",
    "john-anson-ford-amphitheatre": "the-ford",
    "the-belasco-theater": "the-belasco",
    "belasco": "the-belasco",
    "the-observatory-santa-ana": "the-observatory",
    "observatory": "the-observatory",
    "moroccan-lounge": "the-moroccan-lounge",
    "the-masonic-lodge-at-hollywood-forever": "hollywood-forever-masonic-lodge",
    "garden-amp": "garden-amphitheatre",
    "the-wayfarer-costa-mesa": "the-wayfarer",
    # Ticketmaster's spellings.
    "academy-nightclub": "academy-la",
    "catch-one-disco": "catch-one",
    "el-rey-theatre-los-angeles": "el-rey-theatre",
    "glass-house": "the-glass-house",
    "orpheum-theatre": "the-orpheum-theatre",
    "peacock-theater-la": "peacock-theater",
    "roxy-theatre-ca": "the-roxy",
    "shrine-auditorium-ca": "shrine-auditorium",
    "the-fox-theater-pomona": "fox-theater-pomona",
    "the-novo-by-microsoft": "the-novo",
    "hollywood-pantages-theatre": "pantages-theatre",
    "improv-comedy-club-irvine": "irvine-improv",
    "improv-comedy-club-hollywood": "hollywood-improv",
    "brea-improv-comedy-club": "brea-improv",
    "the-comedy-store-main-room": "the-comedy-store",
    "the-comedy-chateau-yorick-showroom": "the-comedy-chateau",
    "the-observatory-north-park": "observatory-north-park",
    "comedy-chateau": "the-comedy-chateau",
    "bram-goldsmith-theater": "the-wallis",
    "the-wallis-annenberg-center-for-the-performing-arts": "the-wallis",
    "saban-theatre-beverly-hills": "saban-theatre",
    "the-saban": "saban-theatre",
    "the-canyon": "the-canyon-agoura-hills",
    "the-canyon-club": "the-canyon-agoura-hills",
    "haha-comedy-club": "ha-ha-comedy-club",
    "the-comedy-store-belly-room": "the-comedy-store",
    "the-comedy-store-original-room": "the-comedy-store",
    "cobb-s-comedy-club": "cobbs-comedy-club",
    "punch-line-comedy-club-san-francisco": "punch-line",
    "improv-comedy-club-san-jose": "san-jose-improv",
    "hi-fi-indy-and-hi-fi-annex": "the-hi-fi-indianapolis",
    "vogue-theatre-in": "the-vogue",
    "the-urban-lounge-ut": "the-urban-lounge",
    "metro-music-hall-ut": "metro-music-hall",
    "orpheum-theatre-tampa": "the-orpheum",
    "harlow-s-night-club-sacramento-ca": "harlow-s",
    "san-jose-improv-comedy-club": "san-jose-improv",
}

# Rooms where every show is comedy, whatever a ticketing feed calls it.
COMEDY_ROOMS = re.compile(r"comedy|improv\b|laugh|punch ?line|ice house|ha ?ha|jester|funny bone|chuckle", re.I)


def slugify(name):
    text = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    slug = re.sub(r"[^a-z0-9]+", "-", text).strip("-")
    return VENUE_ALIASES.get(slug, slug)


def infer_year(month, day, today):
    """Listings often omit the year. Dates far behind today mean next year."""
    candidate = date(today.year, month, day)
    if (today - candidate).days > 60:
        return today.year + 1
    # In January, a show from last week is still on some pages: "Dec 31" isn't next New Year's Eve.
    if (candidate - today).days > 335:
        return today.year - 1
    return today.year


def parse_clock(text):
    match = re.search(r"(\d{1,2})(?::(\d{2}))?\s*([ap])\.?m", text or "", re.I)
    if not match:
        return None
    hour = int(match.group(1)) % 12
    if match.group(3).lower() == "p":
        hour += 12
    return hour, int(match.group(2) or 0)


MONTHS = {name: i + 1 for i, name in enumerate(
    ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"])}


def prekindle(source, fetch, today):
    """An organizer's Prekindle page (prekindle.com/events/<org>), used by Poor David's Pub, Hoots Hall and other
    small rooms. The page's JSON-LD gives each show's name, date and address; the listed card adds
    "Doors 7:00pm, Start 8:00pm"."""
    page = fetch(source["url"])
    cards = {}
    for card in re.split(r'(?=<a[^>]*titleLink"[^>]*href=)', page)[1:]:
        number = re.search(r'prekindle\.com/event/(\d+)-', card[:400])
        if number:
            cards.setdefault(number.group(1), clean_text(card[:5000]))
    events = []
    for item in json_ld_events(page):
        url = (item.get("url") or "").replace("http://", "https://")
        number = re.search(r"/event/(\d+)-", url)
        day = parse_iso(item.get("startDate"))
        if not (number and day):
            continue
        text = cards.get(number.group(1), "")
        start = re.search(r"(?:Start|Show)\s+(\d{1,2}(?::\d{2})?\s*[ap]m)", text, re.I) \
            or re.search(r"(?:January|February|March|April|May|June|July|August|September|October|November|December)"
                         r"\s+\d{1,2}\s+(\d{1,2}(?::\d{2})?\s*[ap]m)", text)  # "Tuesday December 15 8:00pm" (Meanwhile)
        doors = re.search(r"Doors\s+(\d{1,2}(?::\d{2})?\s*[ap]m)", text, re.I)
        day = day.date() if isinstance(day, datetime) else day
        events.append({
            "venue": source["venue"],
            "venue_info": {"address": json_ld_address(item.get("location"))},
            "title": clean_text(item.get("name")),
            "artists": [clean_text(p["name"]) for p in item.get("performer") or [] if isinstance(p, dict) and p.get("name")],
            "start": combine(day, parse_clock(start.group(1)) if start else None),
            "doors": combine(day, parse_clock(doors.group(1))) if doors else None,
            "url": url,
            "ticket_url": url,
            "image": image_url(item.get("image")),
            "sold_out": "SoldOut" in str((item.get("offers") or {}).get("availability")),
            "cancelled": "Cancelled" in str(item.get("eventStatus")),
        })
    return events


def tixr_site(source, fetch, today):
    """Venue sites built on Tixr's Next.js template (Moxi Theater). The page carries Tixr's show list,
    with each show's room, as escaped JSON. `venues` maps Tixr venue names to Scenester ids; shows at
    other rooms are skipped."""
    # Next.js streams its data as JSON string literals in self.__next_f.push([1, "..."]) calls.
    page = ""
    for chunk in re.findall(r'self\.__next_f\.push\(\[1,("(?:[^"\\]|\\.)*")\]\)', fetch(source["url"])):
        try:
            page += json.loads(chunk)
        except ValueError:
            continue
    decoder = json.JSONDecoder()
    events, seen = [], set()
    for match in re.finditer(r'"shows":\[', page):
        try:
            shows, _ = decoder.raw_decode(page, match.end() - 1)
        except ValueError:
            continue
        for show in shows:
            if not isinstance(show, dict) or show.get("id") in seen or not str(show.get("startDate") or "").isdigit():
                continue
            seen.add(show.get("id"))
            place = show.get("venue") or {}
            venue = source["venues"].get(place.get("name"))
            if not venue:
                continue
            events.append({
                "venue": venue,
                "venue_info": {"name": place.get("displayName") or place.get("name"), "address": place.get("address"),
                               "lat": place.get("latitude"), "lon": place.get("longitude")},
                "title": clean_text(show.get("name")),
                "artists": [clean_text(a.get("name")) for a in show.get("artists") or [] if isinstance(a, dict) and a.get("name")],
                "start": datetime.fromtimestamp(int(show["startDate"]) / 1000, timezone.utc),
                "doors": datetime.fromtimestamp(int(show["doorsAt"]) / 1000, timezone.utc) if str(show.get("doorsAt") or "").isdigit() else None,
                "url": show.get("ticketUrl"),
                "ticket_url": show.get("ticketUrl"),
                "image": show.get("flyerUrl"),
                "age": "%d+" % show["ageRestriction"] if show.get("ageRestriction") else None,
                "cancelled": "Cancel" in str(show.get("eventStatus")),
            })
    return events


def turntable(source, fetch, today):
    """Turntable Tickets (<venue>.turntabletickets.com), used by jazz and supper clubs such as
    Parker Jazz Club and The 1905: the full upcoming-shows list their own page requests.
    Each set is its own show."""
    base = source["url"].rstrip("/")
    data = json.loads(fetch(base + "/api/performance/?booking=true&pagination=false"))
    events = []
    for item in data.get("results", data) if isinstance(data, dict) else data:
        show = item.get("show") or {}
        start = parse_iso(item.get("datetime"))
        if not show.get("name") or not start:
            continue
        events.append({
            "venue": source["venue"],
            "title": html.unescape(show["name"]),
            "start": start,
            "url": "%s/shows/%s" % (base, item.get("show_id") or show.get("id")),
            "ticket_url": "%s/shows/%s" % (base, item.get("show_id") or show.get("id")),
            "image": show.get("image"),
            "sold_out": item.get("availability_state") == "sold_out",
        })
    return events


def parse_month_day(text, today):
    """Finds 'Oct 30', 'October 30', 'November 14th' and adds the year."""
    match = re.search(
        r"\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*[.,]?\s+(\d{1,2})(?:st|nd|rd|th)?\b(?:,?\s*(\d{4}))?",
        text, re.I)
    if not match:
        # Some calendars write dates as "11.4", "11/4" or "01/15/27".
        numeric = re.search(r"\b(\d{1,2})[./](\d{1,2})(?:[./](\d{4}|\d{2}))?\b(?![./]\d)", text)
        if not numeric or not (1 <= int(numeric.group(1)) <= 12 and 1 <= int(numeric.group(2)) <= 31):
            return None
        month, day = int(numeric.group(1)), int(numeric.group(2))
        if numeric.group(3):
            year = int(numeric.group(3))
            return date(year + 2000 if year < 100 else year, month, day)
        return date(infer_year(month, day, today), month, day)
    month = MONTHS[match.group(1).lower()]
    day = int(match.group(2))
    year = int(match.group(3)) if match.group(3) else infer_year(month, day, today)
    return date(year, month, day)


def combine(day, clock):
    """No clock means midnight, which scrape.py reports as Time TBA."""
    hour, minute = clock or (0, 0)
    return datetime(day.year, day.month, day.day, hour, minute)


def find_events(node):
    """Events can sit at the top level or deep inside @graph or ItemList."""
    if isinstance(node, list):
        for child in node:
            yield from find_events(child)
    elif isinstance(node, dict):
        if str(node.get("@type", "")).endswith("Event"):
            yield node
        else:
            for child in node.values():
                yield from find_events(child)


def json_ld_events(page):
    for block in re.findall(r"<script[^>]*ld\+json[^>]*>(.*?)</script>", page, re.S):
        try:
            # strict=False: some sites leave raw line breaks inside strings (Utah Symphony)
            yield from find_events(json.loads(block, strict=False))
        except ValueError:
            continue


def image_url(value):
    """JSON-LD images can be a string, a list, or an ImageObject."""
    if isinstance(value, list):
        return image_url(value[0]) if value else None
    if isinstance(value, dict):
        return image_url(value.get("url") or value.get("contentUrl"))
    return value if isinstance(value, str) else None


def parse_iso(value):
    """AEG uses 'TBD' for times it hasn't set, so bad values return None.
    Some JSON-LD uses 'Nov 05, 2026', which has no time."""
    text = str(value).replace("Z", "+00:00")
    # Some sites leave out zero padding ("2026-11-7T18:00-8:00").
    text = re.sub(r"^(\d{4})-(\d{1,2})-(\d{1,2})", lambda m: "%s-%02d-%02d" % (m.group(1), int(m.group(2)), int(m.group(3))), text)
    text = re.sub(r"T(\d{1,2}):(\d{2})(?::(\d{2}))?([+-])(\d{1,2})(?::?(\d{2}))?$",
                  lambda m: "T%02d:%s:%s%s%02d:%s" % (int(m.group(1)), m.group(2), m.group(3) or "00", m.group(4), int(m.group(5)), m.group(6) or "00"), text)
    try:
        return datetime.fromisoformat(text)
    except ValueError:
        pass
    try:
        return datetime.strptime(text, "%b %d, %Y")
    except ValueError:
        return None


def live_nation(source, fetch, today):
    """theecho.com, wiltern.com and friends. Their JSON-LD says 'The Echo' for
    both rooms, so the room comes from which page we fetched."""
    events = []
    locations = source.get("locations")
    for item in json_ld_events(fetch(source["url"])):
        venue = source.get("venue")
        if locations:
            # Promoters with several rooms (The Canyon) name each show's room; rooms outside the region are skipped.
            place = item.get("location")
            place = place[0] if isinstance(place, list) and place else place
            venue = locations.get(html.unescape(place.get("name", "")) if isinstance(place, dict) else "")
            if not venue:
                continue
        events.append({
            "venue": venue,
            # Venue sites mark nearly everything MusicEvent, so a source's own category wins.
            "category_guess": JSON_LD_CATEGORIES.get(item.get("@type")),
            "venue_info": {"address": json_ld_address(item.get("location"))},
            "title": item["name"],
            # Some WordPress calendars stamp local showtimes "+0:00" (Luna Star Cafe), so `local_times` drops the zone.
            "start": parse_iso(item["startDate"]).replace(tzinfo=None) if source.get("local_times") else parse_iso(item["startDate"]),
            "ticket_url": item.get("url") or offer_url(item.get("offers")),
            "image": image_url(item.get("image")),
            "cancelled": "Cancelled" in str(item.get("eventStatus")),
        })
    return events


def offer_url(offers):
    if isinstance(offers, list):
        offers = offers[0] if offers else None
    return offers.get("url") if isinstance(offers, dict) else None


# A venue's own JSON-LD says what kind of show each one is.
JSON_LD_CATEGORIES = {
    "MusicEvent": "music", "ComedyEvent": "comedy", "TheaterEvent": "theater",
    "ScreeningEvent": "film", "DanceEvent": "theater",
}


def json_ld_address(location):
    address = (location or {}).get("address") if isinstance(location, dict) else None
    if isinstance(address, str):
        return address
    if not isinstance(address, dict):
        return None
    region = " ".join(x for x in [address.get("addressRegion"), address.get("postalCode")] if x)
    parts = [address.get("streetAddress"), address.get("addressLocality"), region]
    return ", ".join(p for p in parts if p) or None


def greek(source, fetch, today):
    """A page's JSON-LD events. `place` keeps those whose location name matches it
    (Underground Arts also lists Franklin Music Hall's shows). `places` {pattern: [id, info]} files each
    event under the place whose name or address matches, and leaves out the rest (AMP Concerts)."""
    events = []
    for item in json_ld_events(fetch(source["url"])):
        location = item.get("location")
        place = location.get("name", "") if isinstance(location, dict) else ""
        if source.get("place") and not re.search(source["place"], place, re.I):
            continue
        venue, info = source.get("venue"), None
        if source.get("places"):
            where = "%s %s" % (place, json_ld_address(location) if isinstance(location, dict) else "")
            venue, info = next((v for pattern, v in source["places"].items() if re.search(pattern, where, re.I)), (None, None))
            if not venue:
                continue
        events.append({
            "venue": venue,
            "venue_info": info,
            # Some sites leave a backslash before apostrophes ("WHILE WE\\'RE YOUNG").
            "title": html.unescape(item["name"]).replace("\\'", "'"),
            "start": parse_iso(item["startDate"]),
            "ticket_url": item.get("url"),
            "image": image_url(item.get("image")),
        })
    return events


def aeg(source, fetch, today):
    """Goldenvoice's public feed. Covers The Roxy, El Rey, Fonda, Novo and more,
    so venues are created from the feed itself."""
    cities = set(source["cities"])
    events = []
    for item in json.loads(fetch(source["url"]))["events"]:
        venue = item.get("venue") or {}
        if venue.get("city") not in cities or item.get("private"):
            continue
        title = item["title"]
        names = parse_artists(title.get("headlinersText") or "") + parse_artists(title.get("supportingText") or "")
        media = item.get("media") or {}
        largest = max(media.values(), key=lambda m: m.get("width") or 0, default={})
        ticketing = item.get("ticketing") or {}
        events.append({
            "venue": slugify(venue["title"]),
            "venue_info": {
                "name": venue["title"],
                "address": venue.get("address_line"),
                "city": venue.get("city"),
            },
            "title": title.get("eventTitleText") or title.get("headlinersText"),
            "tour": title.get("tour"),
            "artists": names,
            "start": parse_iso(item["eventDateTimeISO"]),
            "doors": parse_iso(item.get("doorDateTime")),
            "ticket_url": ticketing.get("url"),
            "image": largest.get("file_name"),
            "age": item.get("age"),
            "price": clean_text(item.get("ticketPrice")) or None,
            "sold_out": "sold out" in str(ticketing.get("status")).lower(),
            "cancelled": "cancel" in str(ticketing.get("status")).lower(),
        })
    return events


def ticketweb_plugin(source, fetch, today):
    """WordPress 'tw-' calendar used by the Whisky and Teragram."""
    page = fetch(source["url"])
    cards = page.split('<div class="tw-name">')[1:]
    if not cards and "tw-name" not in page:
        raise ValueError("no tw-name cards found")
    # The image sits just before tw-name, so pair each card with the markup before it.
    chunks = page.split('<div class="tw-name">')
    events = []
    for index, card in enumerate(cards):
        # The title is a link on some sites and plain text on others.
        # Blind Pig leaves a commented-out link after the name.
        title_html = re.sub(r"<!--.*?-->", "", card.split("</div>", 1)[0], flags=re.S)
        link = re.search(r'href="([^"]+)"', title_html) or re.search(r'href="([^"]+/(?:tm-event|event)/[^"]+)"', card)
        name = (link.group(1) if link else source["url"], clean_text(title_html))
        when = re.search(r'tw-event-date">([^<]+)<', card)
        # Catalina leaves that empty and shows the month and day beside the image.
        beside = re.findall(r'name-of-month">\s*(\w+)\s*</div>\s*<div class="date-of-month">\s*(\d+)', chunks[index])
        if not name[1] or not (when or beside):
            continue
        day = parse_month_day(when.group(1) if when else "%s %s" % beside[-1], today)
        if not day:
            continue
        time_match = (re.search(r'tw-event-time">\s*([^<]*\d[^<]*)<', card)
                      or re.search(r'tw-event-time-complete">\s*([^<]*\d[^<]*)<', card))
        doors_match = re.search(r'tw-event-door-time">([^<]*)<', card)
        tickets = re.search(r'href="(https?://[^"]*(?:ticketweb|ticketmaster)\.com/[^"]+)"', card)
        images = re.findall(r'<img[^>]+src="([^"]+)"', chunks[index])
        doors_clock = parse_clock(doors_match.group(1)) if doors_match else None
        attractions = re.search(r'class="tw-attractions">(.*?)</div>', card, re.S)
        support = [clean_text(x) for x in re.findall(r"<span>(.*?)</span>", attractions.group(1))] if attractions else []
        events.append({
            "venue": source["venue"],
            "title": name[1],
            "artists": parse_artists(name[1]) + [a for n in support for a in parse_artists(n)],
            "start": combine(day, parse_clock(time_match.group(1)) if time_match else None),
            "doors": combine(day, doors_clock) if doors_clock else None,
            "url": name[0],
            "ticket_url": tickets.group(1).replace("&amp;", "&") if tickets else name[0],
            "image": images[-1] if images else None,
        })
    return events


def tessera(source, fetch, today):
    """Lodge Room embeds each show as an eventObjects.push({...}) script. A site that lists several rooms
    (Schubas and Lincoln Hall share lh-st.com) names each show's room; "rooms" keeps the ones wanted."""
    events = []
    for block in re.findall(r"eventObjects\.push\((\{.*?\})\);", fetch(source["url"]), re.S):
        # A stray backslash in a description ("\'") is not valid JSON; keep it as a plain backslash.
        try:
            item = json.loads(re.sub(r'\\(?!["\\/bfnrtu])', r"\\\\", block))
        except ValueError:
            continue
        if source.get("rooms") and not re.match(source["rooms"], item.get("venue") or "", re.I):
            continue
        start = datetime.strptime(item["eventDate"].upper(), "%m/%d/%Y %I:%M %p")
        doors_clock = parse_clock(item.get("doors"))
        main = [clean_text(a) for a in item.get("mainArtist") or []]
        support = [clean_text(a) for a in item.get("additionalArtists") or []]
        names = []
        for artist in main + support:
            names.extend(parse_artists(artist))
        events.append({
            "venue": source["venue"],
            "title": " / ".join(main),
            "artists": names,
            "start": start,
            "doors": combine(start, doors_clock) if doors_clock else None,
            "url": item.get("link"),
            "ticket_url": item.get("link"),
            "image": item.get("image"),
        })
    return events


def rockhouse(source, fetch, today):
    """Rockhouse Partners WordPress theme, used by 1720. `rooms` maps a pattern in a show's link to
    the venue it's in (Harlow's and the Starlet Room upstairs): a venue id, or [id, venue info]."""
    page = fetch(source["url"])
    events, seen = [], set()
    cards = re.split(r'(?=<div[^>]*class\s*=\s*"[^"]*eventWrapper)', page)[1:]
    if not cards:
        # The card layout wraps each show in "rhpSingleEvent" instead.
        cards = re.split(r'(?=<div[^>]*class\s*=\s*"[^"]*rhpSingleEvent)', page)[1:]
    for card in cards:
        # Newer Rockhouse pages write `id = "eventTitle"` with spaces (Larimer Lounge, Lost Lake).
        title = re.search(r'id\s*=\s*"eventTitle"[^>]*href="([^"]+)"[^>]*title="([^"]*)"', card)
        # The card layout (Mississippi Pizza) has no title attribute, only the heading inside the link.
        title = title or re.search(r'id\s*=\s*"eventTitle"[^>]*href="([^"]+)"[^>]*>\s*<h\d[^>]*>(.*?)</h\d>', card, re.S)
        date_match = re.search(r'id\s*=\s*"eventDate"[^>]*>\s*([^<]+)<', card)
        if not title or not date_match:
            continue
        day = parse_month_day(date_match.group(1), today)
        if not day:
            continue
        times = re.search(r'eventDoorStartDate.*?<span[^>]*>\s*([^<]+)<', card, re.S)
        if times and "show" in times.group(1).lower():
            # "Doors: 7 pm Show: 8 pm": the show time is what the app lists.
            times = re.search(r'(?i)show:?\s*(.+)', times.group(1))
        tickets = re.search(r'href="(https://www\.etix\.com/[^"]+)"', card)
        image = re.search(r'<img[^>]+src="([^"]+)"', card)
        age = re.search(r'eventAgeRestriction[^>]*>\s*([^<]+?)\s*<', card)
        start = combine(day, parse_clock(times.group(1)) if times else None)
        if (title.group(1), start) in seen:
            continue  # Some pages print each card twice (a slider and the list).
        seen.add((title.group(1), start))
        room = next((v for pattern, v in (source.get("rooms") or {}).items() if re.search(pattern, title.group(1))), None)
        # A room is a venue id, or [venue id, its name and address] for a room no other source names.
        if not room and not source.get("venue"):
            continue  # a promoter's list, whose other venues aren't wanted (The Broadberry)
        venue, info = (room if isinstance(room, list) else [room or source["venue"], None])
        events.append({
            "venue": venue,
            "venue_info": info,
            "title": clean_text(html.unescape(title.group(2))),
            "start": start,
            "url": title.group(1),
            "ticket_url": tickets.group(1) if tickets else title.group(1),
            "image": image.group(1) if image else None,
            "age": clean_text(age.group(1)) if age else None,
        })
    return events


def plot_cards(source, fetch, today):
    """The Mint's homepage cards."""
    page = fetch(source["url"])
    events = []
    for card in page.split('class="listing plotCard')[1:]:
        title = re.search(r'data-signal-object-title="([^"]+)"', card)
        when = re.search(r"listing-date-time[^>]*>\s*<span>([^<]+)</span>", card)
        url = re.search(r'href="(https://[^"]*/listing/[^"]+)"', card)
        if not title or not when:
            continue
        day = parse_month_day(when.group(1), today)
        if not day:
            continue
        tickets = re.search(r'href="(https://link\.dice\.fm/[^"]+)"', card)
        image = re.search(r'srcset="([^" ]+)', card)
        events.append({
            "venue": source["venue"],
            "title": clean_text(title.group(1)),
            "start": combine(day, parse_clock(when.group(1))),
            "url": url.group(1) if url else None,
            "ticket_url": tickets.group(1) if tickets else (url.group(1) if url else None),
            "image": image.group(1) if image else None,
        })
    return events


def table_listing(source, fetch, today):
    """Permanent Records Roadhouse: a hand-built HTML table."""
    page = fetch(source["url"])
    events = []
    for row in re.split(r"<tr[^>]*>", page, flags=re.I)[1:]:
        match = re.search(r"<i>\s*\w+,\s*([A-Za-z]+\s+\d{1,2}(?:st|nd|rd|th)?)\s*-\s*([^<]+)</i>(.*?)</font>", row, re.S | re.I)
        if not match or "coming soon" in match.group(3).lower():
            continue
        day = parse_month_day(match.group(1), today)
        if not day:
            continue
        names = [clean_text(n) for n in re.split(r"<br\s*/?>", match.group(3), flags=re.I)]
        names = [n for n in names if n]
        if not names:
            continue
        artists = []
        for name in names:
            artists.extend(parse_artists(name))
        tickets = re.search(r'href="(https://link\.dice\.fm/[^"]+)"', row)
        events.append({
            "venue": source["venue"],
            "title": ", ".join(names),
            "artists": artists,
            "start": combine(day, parse_clock(match.group(2))),
            "ticket_url": tickets.group(1) if tickets else source["url"],
        })
    return events


def next_data(page):
    match = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', page, re.S)
    if not match:
        raise ValueError("no __NEXT_DATA__ on page")
    return json.loads(match.group(1))["props"]["pageProps"]


def dice_event(item):
    venue = (item.get("venues") or [{}])[0]
    name = (venue.get("name") or "").strip()
    dates = item.get("dates") or {}
    start = parse_iso(dates.get("event_start_date"))
    if not name or "tba" in name.lower() or not start:
        return None
    city = venue.get("city") or {}
    location = city.get("location") or {}
    price = (item.get("price") or {}).get("amount_from")
    return {
        "venue": slugify(name),
        "venue_info": {
            "name": name,
            "address": (venue.get("address") or "").replace(", United States", ""),
            "neighborhood": city.get("name"),
            "lat": location.get("lat"),
            "lon": location.get("lng"),
        },
        "title": item["name"],
        "start": start,
        "ticket_url": "https://dice.fm/event/" + item["id"],
        "image": (item.get("images") or {}).get("square"),
        "price": "From $%d" % round(price / 100) if price else None,
        "sold_out": item.get("status") == "sold-out",
        "cancelled": item.get("status") == "cancelled",
    }


def dice_city(source, fetch, today):
    """DICE's city pages. Their robots rules allow listings that link back.
    Each category shows only its soonest 20 or so shows."""
    seen = {}
    categories = {}
    for path, category in source["categories"].items():
        for item in next_data(fetch("%s/%s" % (source["url"], path)))["events"]:
            seen[item["id"]] = item
            categories.setdefault(item["id"], category)
        time.sleep(1)
    events = []
    for item_id, item in seen.items():
        event = dice_event(item)
        if event:
            # DICE files some screenings and comedy nights under theater; the title knows better.
            event["category"] = title_category(item["name"]) or categories[item_id]
            events.append(event)
    return events


def dice_venues(source, fetch, today):
    """DICE venue pages, each with that room's own calendar."""
    seen = {}
    failures = []
    for slug in source["venues"]:
        try:
            profile = next_data(fetch("https://dice.fm/venue/" + slug))["profile"]
        except Exception as error:
            failures.append("%s: %s" % (slug, error))
            continue
        for section in profile.get("sections") or []:
            for item in section.get("events") or []:
                seen[item["id"]] = item
        time.sleep(1)
    if failures and not seen:
        raise ValueError("; ".join(failures)[:200])
    return [e for e in (dice_event(item) for item in seen.values()) if e]


LA_PHIL_SITES = {
    "Hollywood Bowl": "https://www.hollywoodbowl.com",
    "The Ford": "https://www.theford.com",
}


def la_phil(source, fetch, today):
    """One feed covers Walt Disney Concert Hall, the Hollywood Bowl and the Ford."""
    events = []
    for item in json.loads(fetch(source["url"]))["docs"]:
        event = item.get("event") or {}
        venue = (event.get("venue") or {}).get("title")
        if venue not in source["venues"]:
            continue
        custom = (item.get("attributes") or {}).get("custom") or {}
        start = parse_iso(item.get("startDate"))
        if not start:
            continue
        if item.get("hideStartTime"):
            start = datetime.combine(start.astimezone(LA).date(), datetime.min.time())
        names = []
        # Pop shows bill acts in separate fields; orchestra programs are not lineups.
        if venue in LA_PHIL_SITES:
            # Headliners are separated by line breaks in the formatted title.
            billed = re.sub(r"<br\s*/?>", " / ", event.get("richTitle_html") or "")
            names = parse_artists(clean_text(billed) or event.get("title") or "")
            for field in ("second_billing_html", "third_billing_html"):
                names += parse_artists(clean_text(custom.get(field)))
        site = LA_PHIL_SITES.get(venue, "https://www.laphil.com")
        events.append({
            "venue": slugify(venue),
            "venue_info": {"name": venue},
            "title": clean_text(item.get("displayTitle") or event.get("title")),
            "artists": names,
            "start": start,
            "url": site + item["url"],
            "ticket_url": site + item["url"],
            "image": (event.get("image") or {}).get("url"),
            "sold_out": item.get("bookingStatus") == "soldOut",
        })
    return events


def tribe_events(source, fetch, today):
    """WordPress sites running The Events Calendar, which has a public JSON feed.
    `category_map` [[pattern, category], ...] reads the site's own event categories (The Rockwell).
    `params` adds feed filters ({"categories": "tunes"}); `places` {pattern: [id, info]} keeps only
    the locations a chain's feed names that match, each as its own venue (Truck Yard)."""
    events = []
    url = "%s/wp-json/tribe/events/v1/events?%s" % (source["url"], urllib.parse.urlencode(
        dict({"per_page": 50, "start_date": today.isoformat()}, **source.get("params", {}))))
    skip = re.compile(source["skip"], re.I) if source.get("skip") else None
    for _ in range(source.get("pages", 4)):
        data = json.loads(fetch(url))
        for item in data.get("events") or []:
            categories = " ".join(c.get("name", "") for c in item.get("categories") or [])
            title = clean_text(re.split(r"<\s*/?br\s*/?>", item.get("title") or "")[0])
            if skip and (skip.search(title) or skip.search(categories)):
                continue
            venue = item.get("venue") if isinstance(item.get("venue"), dict) else {}
            name = clean_text(venue.get("venue")) or source.get("name") or ""
            address = ", ".join(x for x in [venue.get("address"), venue.get("city")] if x)
            if source.get("citywide") and (not venue.get("venue") or re.search(
                    source.get("skip_places", "$^"), "%s %s" % (name, address), re.I)):
                continue  # a citywide series' event with no hall named, or one out of town
            place = None
            if source.get("places"):
                place = next((v for pattern, v in source["places"].items() if re.search(pattern, name, re.I)), None)
                if not place:
                    continue
            image = item.get("image") if isinstance(item.get("image"), dict) else {}
            start = datetime.strptime(item["start_date"], "%Y-%m-%d %H:%M:%S")
            if item.get("all_day"):
                start = start.replace(hour=0, minute=0)
            events.append({
                # A citywide series (Columbus Jazz Orchestra) plays several halls; `venue_map` points
                # names the app spells differently ("Lincoln Theatre") at their existing venue.
                "venue": place[0] if place else source.get("venue") or next(
                    (v for pattern, v in (source.get("venue_map") or {}).items() if re.search(pattern, name, re.I)), slugify(name)),
                "venue_info": place[1] if place else {"name": name, "address": address or None},
                "title": title,
                "start": start,
                "url": item.get("url"),
                "ticket_url": item.get("website") or item.get("url"),
                "image": image.get("url"),
                "price": clean_text(item.get("cost")) or None,
                "category_guess": next((c for pattern, c in source.get("category_map", [])
                                        if re.search(pattern, categories, re.I)), None),
            })
        url = data.get("next_rest_url")
        if not url:
            break
        time.sleep(1)
    return events


def eventbrite_organizer(source, fetch, today):
    """An organizer's Eventbrite page, for rooms with no site of their own. `place` keeps events
    whose venue name or city matches it (Galactic Panther also runs a room in Morgantown);
    `drop` is a regex removed from titles ("LIVE MUSIC: ")."""
    data = next_data(fetch(source["url"]))
    events = []
    for item in data.get("upcomingEvents") or []:
        start = parse_iso("%sT%s" % (item.get("start_date"), item.get("start_time")))
        if not start:
            continue
        if source.get("place"):
            venue = item.get("primary_venue") or {}
            where = "%s %s" % (venue.get("name") or "", (venue.get("address") or {}).get("city") or "")
            if not re.search(source["place"], where, re.I):
                continue
        image = item.get("image") or {}
        availability = item.get("ticket_availability") or {}
        events.append({
            "venue": source["venue"],
            "title": clean_text(re.sub(source["drop"], "", item["name"], flags=re.I)) if source.get("drop") else item["name"],
            "start": start,
            "ticket_url": item.get("url"),
            "image": image.get("url"),
            "sold_out": availability.get("is_sold_out"),
            "cancelled": item.get("is_cancelled"),
        })
    return events


def squarespace_events(source, fetch, today):
    """A Squarespace events page, read from its HTML: Squarespace's robots.txt disallows the
    ?format=json view. Each event is an <article class="eventlist-event">; the current template's
    "add to Google Calendar" link carries the exact UTC start, older ones (Mad Planet) write the date
    out. The oldest (Red Light Cafe) list "Sunday, December 13, 2026, 8:00 PM" under each title.
    The Smell titles events with the date, so the lineup is taken from the excerpt. `places`
    {pattern: [id, info]} files each event of a citywide page (Shreveport Common) under the place it
    names, and leaves out the rest. `category_map` [[pattern, category], ...] reads the page's own
    event categories (Manship Theatre's "Film Showings")."""
    page = fetch(source["url"])
    base = "{0.scheme}://{0.netloc}".format(urllib.parse.urlsplit(source["url"]))
    events, seen = [], set()
    dated = re.compile(r"^\w+day,?\s+\w+\s+\d{1,2}(,\s*\d{4})?$")

    def add(href, title, start, image, names=(), place=None, guess=None):
        url = urllib.parse.urljoin(base, href)
        if (url, start) in seen or not title:
            return
        seen.add((url, start))
        events.append({"venue": place[0] if place else source["venue"], "venue_info": place[1] if place else None, "category_guess": guess,
                       "title": " / ".join(names) or title, "artists": list(names),
                       "start": start, "url": url, "ticket_url": url, "image": image})

    for article in re.split(r'<article class="eventlist-event', page)[1:]:
        if article.lstrip(' "').startswith("eventlist-event--past"):
            continue
        link = re.search(r'<h1[^>]*>\s*<a href="([^"]+)"[^>]*>(.*?)</a>', article, re.S)
        if not link:
            continue
        place = None
        if source.get("places"):
            name = re.search(r'eventlist-meta-address[^>]*>\s*([^<]+?)\s*<', article)
            place = next((v for pattern, v in source["places"].items() if name and re.search(pattern, name.group(1), re.I)), None)
            if not place:
                continue
        title = clean_text(html.unescape(re.sub(r"<[^>]+>", "", link.group(2))))
        image = re.search(r'data-image="([^"]+)"', article)
        utc = re.search(r"calendar/event\?action=TEMPLATE[^\"]*?dates=(\d{8}T\d{6}Z)", article)
        clock = re.search(r'class="event-time-(?:localized-start|12hr-start|12hr)"[^>]*>\s*([^<]+?)\s*<', article)
        day = re.search(r'class="event-date" datetime="(\d{4}-\d{2}-\d{2})"', article)
        written = re.search(r'eventlist-meta-date">\s*\w+day, (\w+ \d{1,2}, \d{4})', article)
        if utc:
            start = datetime.strptime(utc.group(1), "%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc)
        elif day or written:
            first = date.fromisoformat(day.group(1)) if day else datetime.strptime(written.group(1), "%B %d, %Y").date()
            start = combine(first, parse_clock(clock.group(1)) if clock else None)
        else:
            continue
        names = []
        excerpt = re.search(r'class="eventlist-(?:excerpt|description)">(.*?)</div>', article, re.S)
        if dated.match(title) and excerpt:
            for line in re.findall(r"<p[^>]*>(.*?)</p>", excerpt.group(1), re.S):
                line = clean_text(html.unescape(re.sub(r"<[^>]+>", "", line)).replace("\u200d", ""))
                if not line or re.match(r"(and )?more (tba|tbd|to be announced)", line, re.I):
                    continue
                if re.search(r"\d\s*[ap]\.?m\b|\$\d|tickets?|doors|free\b|all ages|\b21\+", line, re.I):
                    break
                names.extend(parse_artists(re.sub(r"\(.*?\)", "", line)))
        kinds = re.search(r'class="eventlist-cats">(.*?)</div>', article, re.S)
        guess = next((c for pattern, c in source.get("category_map", [])
                      if kinds and re.search(pattern, re.sub(r"<[^>]+>", " ", kinds.group(1)), re.I)), None)
        add(link.group(1), title, start, image.group(1) if image else None, names, place, guess)

    if not events:
        for href, title, rest in re.findall(r'<h1>\s*<a href="(/[^"]+)">(.*?)</a>\s*</h1>(.{0,1500})', page, re.S):
            when = re.search(r"<div>\s*\w+day, (\w+ \d{1,2}, \d{4})(?:,\s*(\d{1,2}:\d{2}\s*[AP]M))?", rest)
            if not when:
                continue
            first = datetime.strptime(when.group(1), "%B %d, %Y").date()
            image = re.search(r'data-image="([^"]+)"', rest)
            add(href, clean_text(html.unescape(re.sub(r"<[^>]+>", "", title))),
                combine(first, parse_clock(when.group(2)) if when.group(2) else None), image.group(1) if image else None)
    return [e for e in events if (e["start"].date() if isinstance(e["start"], datetime) else e["start"]) >= today - timedelta(days=1)]


def troubadour(source, fetch, today):
    """The Troubadour's homepage, which gives dates but no times."""
    events = []
    seen = set()
    # The site sometimes answers with a short placeholder page, so try again.
    for attempt in range(3):
        page = fetch(source["url"])
        if 'class="date"' in page:
            break
        time.sleep(5)
    for card in re.split(r'class="(?:splide__slide|eventItem)[" ]', page)[1:]:
        day_match = re.search(r'class="date">\s*([^<]+?)\s*<', card)
        title = re.search(r'<h3[^>]*>\s*<a href="([^"]+)"[^>]*>(.*?)</a>', card, re.S)
        if not day_match or not title:
            continue
        day = parse_month_day(day_match.group(1), today)
        if not day or title.group(1) in seen:
            continue
        seen.add(title.group(1))
        tickets = re.search(r'<a href="([^"]+)"[^>]*class="tickets', card)
        image = re.search(r'<img[^>]+src="([^"]+)"', card)
        tagline = re.search(r'class="tagline">\s*(.*?)\s*</h4>', card, re.S)
        events.append({
            "venue": source["venue"],
            "title": clean_text(title.group(2)),
            "tour": clean_text(tagline.group(1)) if tagline else None,
            "start": combine(day, None),
            "url": title.group(1),
            "ticket_url": tickets.group(1).replace("&amp;", "&") if tickets else title.group(1),
            "image": image.group(1) if image else None,
            "sold_out": "soldout" in card.lower().replace(" ", ""),
        })
    return events


# Music, Arts & Theatre, and Film.
TICKETMASTER_SEGMENTS = {"KZFzniwnSyZfZ7v7nJ": "music", "KZFzniwnSyZfZ7v7na": "theater", "KZFzniwnSyZfZ7v7nn": "film"}


def ticketmaster_category(item):
    classification = (item.get("classifications") or [{}])[0]
    segment = TICKETMASTER_SEGMENTS.get((classification.get("segment") or {}).get("id"), "other")
    genre = ((classification.get("genre") or {}).get("name") or "").lower()
    if segment == "theater" and "comedy" in genre:
        return "comedy"
    if segment == "music" and genre in ("dance/electronic", "electronic", "house", "techno"):
        return "party"
    if segment == "theater" and genre not in ("theatre", "musical", "opera", "dance", "classical", "performance art", "children's theatre", "magic & illusion", "cultural", "spectacular", "circus & specialty acts", "puppetry", "variety"):
        return "theater" if "theat" in genre or "music" in genre else "other"
    return segment


def ticketmaster_links(attraction):
    """A performer's own pages, as Ticketmaster lists them for that show."""
    external = attraction.get("externalLinks") or {}
    links = {}
    for ours, theirs in (("website", "homepage"), ("instagram", "instagram"), ("tiktok", "tiktok"), ("soundcloud", "soundcloud"),
                         ("spotify", "spotify"), ("youtube", "youtube"), ("applemusic", "itunes")):
        url = ((external.get(theirs) or [{}])[0]).get("url")
        if url:
            links[ours] = url
    return links


TICKETMASTER_NOT_SHOWS = re.compile(r"\b(parking|vip|package|suite|premium|shuttle|upgrade|voucher|gift card|add-?on)\b", re.I)


def parse_ticketmaster(item):
    if TICKETMASTER_NOT_SHOWS.search(item.get("name", "")):
        return None
    # Ticketmaster sometimes files an overseas show under a local venue with a similar name
    # (Adelaide tours turned up at North Hollywood's Comedy Chateau). The show's own time zone gives it away.
    zone = (item.get("dates") or {}).get("timezone") or ""
    if zone and not zone.startswith("America/") and zone != "Pacific/Honolulu":
        return None
    embedded = item.get("_embedded") or {}
    venue = (embedded.get("venues") or [{}])[0]
    start_info = (item.get("dates") or {}).get("start") or {}
    if not venue.get("name") or not start_info.get("localDate"):
        return None
    clock = "%sT%s" % (start_info["localDate"], start_info.get("localTime") or "00:00:00")
    images = sorted(item.get("images") or [], key=lambda i: i.get("width") or 0)
    prices = item.get("priceRanges") or []
    location = venue.get("location") or {}
    status = ((item.get("dates") or {}).get("status") or {}).get("code")
    return {
        "venue": slugify(venue["name"]),
        "venue_info": {
            "name": venue["name"],
            "address": ", ".join(x for x in [(venue.get("address") or {}).get("line1"), (venue.get("city") or {}).get("name")] if x),
            "city": (venue.get("city") or {}).get("name"),
            "lat": float(location["latitude"]) if location.get("latitude") else None,
            "lon": float(location["longitude"]) if location.get("longitude") else None,
        },
        "title": item["name"],
        "artists": [a["name"] for a in embedded.get("attractions") or [] if a.get("name")],
        "artist_links": {a["name"]: ticketmaster_links(a) for a in embedded.get("attractions") or []
                         if a.get("name") and ticketmaster_links(a)},
        "start": parse_iso(clock),
        "ticket_url": item.get("url"),
        "image": images[-1].get("url") if images else None,
        "price": "From $%d" % round(prices[0]["min"]) if prices and prices[0].get("min") else None,
        "cancelled": status in ("cancelled", "postponed"),
        "category": "comedy" if COMEDY_ROOMS.search(venue["name"]) else ticketmaster_category(item),
    }


def within(info, center, miles):
    """Whether a venue is inside the circle. A venue without coordinates is trusted, since
    Ticketmaster's own radius search already chose it."""
    if info.get("lat") is None or info.get("lon") is None:
        return True
    lat1, lon1, lat2, lon2 = map(math.radians, (center[0], center[1], info["lat"], info["lon"]))
    a = math.sin((lat2 - lat1) / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2
    return 3958.8 * 2 * math.asin(math.sqrt(a)) <= miles + 2


def ticketmaster(source, fetch, today):
    """Ticketmaster's Discovery API. Needs a free key in TM_API_KEY."""
    key = os.environ.get("TM_API_KEY")
    if not key:
        raise Skip()
    cities = set(source.get("cities") or [])
    # Each search is a circle around a city center (newer regions: everything within `radius`
    # miles), a market number, or a city and state for markets whose number isn't known.
    center = source.get("center")
    if center:
        searches = [{"latlong": "%s,%s" % center, "radius": source.get("radius", 50), "unit": "miles"}]
    elif source.get("places"):
        searches = [{"city": city, "stateCode": state} for city, state in source["places"]]
    else:
        searches = [{"dmaId": d} for d in (source["dma"] if isinstance(source["dma"], list) else [source["dma"]])]
    # Ticketmaster stops at 1,000 results per search, so big markets search each segment
    # (music, arts, film...) on its own to reach further ahead.
    segment_groups = [[s] for s in TICKETMASTER_SEGMENTS] if source.get("split_segments") else [TICKETMASTER_SEGMENTS]
    # The cap also cuts off far-off dates (summer amphitheater seasons), so each search
    # covers one month at a time, a year ahead.
    start = datetime.combine(today, datetime.min.time())
    windows = []
    for _ in range(source.get("months", 12)):
        end = start + timedelta(days=source.get("window_days", 31))
        windows.append({"startDateTime": start.strftime("%Y-%m-%dT%H:%M:%SZ"), "endDateTime": end.strftime("%Y-%m-%dT%H:%M:%SZ")})
        start = end
    events, seen = [], set()
    queries = [(search, window, segments) for search in searches for window in windows for segments in segment_groups]
    for search, window, segments in queries:
        for page in range(5):  # 5 pages of 200 is Ticketmaster's limit
            query = urllib.parse.urlencode(dict(search, **window, **{
                "apikey": key, "segmentId": ",".join(segments),
                "size": 200, "page": page, "sort": "date,asc", "locale": "en-us",
            }))
            try:
                data = json.loads(fetch("https://app.ticketmaster.com/discovery/v2/events.json?" + query))
            except Exception as error:
                raise ValueError(type(error).__name__ + ": " + str(error).replace(key, "***"))
            for item in (data.get("_embedded") or {}).get("events") or []:
                event = parse_ticketmaster(item)
                if not event:
                    continue
                # A neighboring state whose own city has its own list.
                venue = ((item.get("_embedded") or {}).get("venues") or [{}])[0]
                if (venue.get("state") or {}).get("stateCode") in (source.get("skip_states") or []):
                    continue
                inside = (within(event["venue_info"], center, source.get("radius", 50)) if center
                          else event["venue_info"]["city"] in cities)
                if inside and item.get("id") not in seen:
                    seen.add(item.get("id"))
                    events.append(event)
            info = data.get("page") or {}
            time.sleep(0.3)
            if page + 1 >= (info.get("totalPages") or 0):
                break
    return events


def new_beverly(source, fetch, today):
    """Quentin Tarantino's New Beverly Cinema."""
    events = []
    for card in fetch(source["url"]).split('<article class="event-card')[1:]:
        link = re.search(r'href="([^"]+)"', card)
        title = re.search(r'event-card__title">\s*(.*?)\s*</h4>', card, re.S)
        month = re.search(r'event-card__month">([^<]+)<', card)
        number = re.search(r'event-card__numb">(\d+)<', card)
        if not (link and title and month and number):
            continue
        day = parse_month_day("%s %s" % (month.group(1), number.group(1)), today)
        clock = re.search(r'event-card__time">([^<]+)<', card)
        note = re.search(r'event-card__link">\s*([^<]+?)\s*<', card)
        image = re.search(r'<img src="([^"]+)"', card)
        events.append({
            "venue": source["venue"],
            "title": clean_text(title.group(1)),
            "start": combine(day, parse_clock(clock.group(1)) if clock else None),
            "url": link.group(1),
            "ticket_url": link.group(1),
            "image": image.group(1) if image else None,
            "sold_out": bool(note and "sold out" in note.group(1).lower() and "door" not in note.group(1).lower()),
        })
    return events


def improv(source, fetch, today):
    """Improv comedy clubs. Lineups follow 'ft.' in the title."""
    events = []
    for card in re.split(r'<a class="item[ "]', fetch(source["url"]))[1:]:
        link = re.search(r'href="([^"]+)"', card)
        month = re.search(r"<dt>(\w+)</dt>\s*<dd>(\d+)", card)
        main = re.search(r'lt-main">(.*?)</span>', card, re.S) or re.search(r"<h3>(.*?)</h3>", card, re.S)
        if not (link and month and main):
            continue
        day = parse_month_day("%s %s" % month.groups(), today)
        rest = re.search(r'lt-rest">(.*?)</span>', card, re.S)
        times = re.search(r'class="times">(.*?)</div>', card, re.S)
        clocks = [parse_clock(t) for t in re.findall(r"<span>([^<]+)</span>", times.group(1))] if times else []
        room = re.search(r'class="city">\s*@?\s*([^<]+?)\s*<', card)
        image = re.search(r'data-src="([^"]+)"', card)
        lineup = clean_text(rest.group(1)) if rest else ""
        lineup = re.sub(r"^\s*(ft\.?|feat\.?|featuring|with|w/)\s*", "", lineup, flags=re.I)
        url = urllib.parse.urljoin(source["url"], link.group(1))
        # One card can list several showtimes on the same day.
        for clock in [c for c in clocks if c] or [None]:
            events.append({
                "venue": source["venue"],
                "title": clean_text(main.group(1)),
                "tour": room.group(1) if room else None,
                "artists": [n.strip() for n in re.split(r",\s*|\s+and\s+|\s*&\s*", lineup) if 2 <= len(n.strip()) <= 40],
                "start": combine(day, clock),
                "url": url,
                "ticket_url": url,
                "image": image.group(1) if image else None,
                "sold_out": "soldout" in card.replace(" ", "").lower(),
            })
    return events


def comedy_store(source, fetch, today):
    """The Comedy Store's month calendar, this month and next. Each show names
    its room (Main, Original, Belly) and links each comic on the lineup."""
    events = []
    base = source["url"].rstrip("/")
    following = date(today.year + (today.month == 12), today.month % 12 + 1, 1)
    for url in (base + "/", "%s/%d-%02d" % (base, following.year, following.month)):
        try:
            page = fetch(url)
        except Exception:
            if events:
                continue
            raise
        for card in page.split("show-item")[1:]:
            link = re.search(r'href="(/calendar/show/[^"]+)"', card)
            title = re.search(r'show-title">\s*<a[^>]*>(.*?)</a>', card, re.S)
            when = re.search(r"fa-calendar\"></i>&nbsp;\w+, (\w+ \d{1,2})", card)
            clock = re.search(r"fa-clock\"></i>&nbsp;([^<]+)<", card)
            if not (link and title and when):
                continue
            day = parse_month_day(when.group(1), today)
            room = re.search(r'pe-1 me-1">\w+</span>([^<]+)</h3>', card)
            lineup = re.findall(r'lineup-item[^>]*><a[^>]*>(?:<img[^>]*>)?([^<]+)</a>', card)
            image = re.search(r'<img src="(//[^"]+)"', card)
            show_url = urllib.parse.urljoin(base, link.group(1))
            tickets = re.search(r'href="(https?://[^"]+)"[^>]*the-ticket btn-store', card)
            events.append({
                "venue": source["venue"],
                "title": clean_text(title.group(1)),
                "tour": clean_text(room.group(1)) if room else None,
                "artists": list(dict.fromkeys(clean_text(n) for n in lineup if clean_text(n))),
                "start": combine(day, parse_clock(clock.group(1)) if clock else None),
                "url": show_url,
                "ticket_url": tickets.group(1) if tickets else show_url,
                "image": "https:" + image.group(1) if image else None,
                "sold_out": "sold out" in card.lower(),
            })
    return events


def laugh_factory(source, fetch, today):
    """Laugh Factory sells through Eventbrite but lists shows with real timestamps."""
    page = fetch(source["url"])
    events = []
    for card in page.split('<time class="')[1:]:
        stamp = re.search(r'dateTime="([^"]+)"', card)
        title = re.search(r'_title">(.*?)</h3>', card, re.S)
        if not (stamp and title):
            continue
        lineup = re.search(r'_description">(.*?)</p>', card, re.S)
        ticket = re.search(r"eventbrite-checkout-(\d+)", card)
        names = re.split(r",\s*|\s+and\s+", clean_text(lineup.group(1)).rstrip("!.")) if lineup else []
        events.append({
            "venue": source["venue"],
            "title": re.sub(r"\s+\d{1,2}:\d{2}\s*[AP]M$", "", clean_text(title.group(1))),
            "artists": [n.strip() for n in names if 2 <= len(n.strip()) <= 40],
            "start": parse_iso(stamp.group(1)),
            "ticket_url": "https://www.eventbrite.com/e/%s" % ticket.group(1) if ticket else source["url"],
            "url": source["url"],
        })
    return events


CINEMATHEQUE_VENUES = {"Los Feliz Theatre": "los-feliz-3", "Aero Theatre": "aero-theatre", "Egyptian Theatre": "egyptian-theatre"}


def cinematheque(source, fetch, today):
    """American Cinematheque runs the Egyptian, the Aero and the Los Feliz 3."""
    events = []
    fields = "id,title,link,acf"
    for page in range(1, source.get("pages", 4) + 1):
        url = "%s?per_page=100&page=%d&orderby=date&order=desc&_fields=%s" % (source["url"], page, fields)
        try:
            items = json.loads(fetch(url))
        except Exception:
            break
        for item in items:
            acf = item.get("acf") or {}
            hero = acf.get("event_hero") or {}
            locations = (acf.get("location_section") or {}).get("locations") or [{}]
            place = (locations[0].get("location_select") or {}).get("name")
            if place not in CINEMATHEQUE_VENUES or not hero.get("dates"):
                continue
            try:
                day = datetime.strptime(hero["dates"].title(), "%a %b %d, %Y").date()
            except ValueError:
                continue
            if day < today:
                continue
            details = acf.get("event_details") or {}
            director = clean_text(details.get("director"))
            events.append({
                "venue": CINEMATHEQUE_VENUES[place],
                "title": clean_text(hero.get("hero_title") or (item.get("title") or {}).get("rendered")),
                "tour": "Directed by " + director if director else None,
                "start": combine(day, parse_clock(hero.get("times"))),
                "url": item.get("link"),
                "ticket_url": item.get("link"),
                "image": hero.get("image_url"),
                "price": clean_text(hero.get("pricing")) or None,
                "sold_out": bool(hero.get("sold_out")),
            })
        if len(items) < 100:
            break
        time.sleep(1)
    return events


def club_events(source, fetch, today):
    """The Exchange LA, Academy, Avalon and Bardot sites, which share one template."""
    events = []
    for card in fetch(source["url"]).split('class="events__item"')[1:]:
        date = re.search(r"(\d{1,2})\.(\d{1,2})\.(\d{2})\b", card)
        link = re.search(r'href="(https://[^"]+/event/[^"]+)"', card)
        title = re.search(r'event__content-title[^>]*>(.*?)</', card, re.S)
        if not (date and link and title):
            continue
        month, day, year = (int(x) for x in date.groups())
        image = re.search(r'data-lazy-srcset="([^" ]+)', card)
        tickets = re.search(r'href="(https://[^"]*(?:ticketweb|eventbrite|tixr|seetickets)[^"]+)"', card)
        clock = re.search(r"\b(\d{1,2}(?::\d{2})?\s*[ap]\.?m)\b", clean_text(card), re.I)
        events.append({
            "venue": source["venue"],
            "title": clean_text(title.group(1)),
            "start": combine(date_type(2000 + year, month, day), parse_clock(clock.group(1)) if clock else None),
            "url": link.group(1),
            "ticket_url": tickets.group(1).replace("&amp;", "&") if tickets else link.group(1),
            "image": image.group(1) if image else None,
        })
    return events


def nightjar_cinema(source, fetch, today):
    """Vidiots and the Frida run on the same cinema platform, whose 'coming soon'
    page lists every upcoming screening as JSON-LD. `local_time` drops a wrong "+00:00" stamped
    on local times (the Trylon)."""
    events = []
    for item in json_ld_events(fetch(source["url"])):
        start = parse_iso(item.get("startDate"))
        if not start:
            continue
        if source.get("local_time"):
            start = start.replace(tzinfo=None)
        if source.get("place"):
            # One calendar for several rooms (New York Comedy Club): keep this room's shows.
            place = item.get("location") or {}
            place = place[0] if isinstance(place, list) and place else place
            if not isinstance(place, dict) or not re.search(source["place"], str(place.get("name", "")), re.I):
                continue
        # Names arrive as "Primetime - 11/4/26 @ 7:30 pm".
        title = re.sub(r"\s+-\s+\d{1,2}/\d{1,2}/\d{2}\s+@.*$", "", clean_text(item.get("name")))
        offers = item.get("offers") if isinstance(item.get("offers"), list) else [item.get("offers") or {}]
        events.append({
            "venue": source["venue"],
            "title": title,
            "start": start,
            "ticket_url": item.get("url"),
            "url": item.get("url"),
            "image": image_url(item.get("image")),
            "sold_out": any("SoldOut" in str((o or {}).get("availability")) for o in offers),
        })
    return events


def alamo(source, fetch, today):
    """Alamo Drafthouse's schedule. Only special screenings and repertory
    series are kept, so new releases don't crowd out everything else."""
    data = json.loads(fetch(source["url"]))["data"]
    special = {}
    for presentation in data.get("presentations") or []:
        if presentation.get("event") or presentation.get("primaryCollectionSlug"):
            special[presentation["slug"]] = presentation
    market = (data.get("market") or [{}])[0].get("cinemas") or []
    cinemas = {c["id"]: c.get("name") for c in market}
    # Each cinema's name and address, for a venue the city's list doesn't have yet.
    info = {c["id"]: {"name": "Alamo Drafthouse %s" % c.get("name"), "lat": c.get("latitude"), "lon": c.get("longitude"),
                      "address": "%s, %s, %s %s" % (c["street1"], c.get("city"), c.get("state"), c.get("postalCode")) if c.get("street1") else None}
            for c in market}
    # Markets with several theaters map each one to its own venue.
    venue_for = {cid: (source.get("cinemas") or {}).get(name, source.get("venue")) for cid, name in cinemas.items()}
    events = []
    for session in data.get("sessions") or []:
        presentation = special.get(session.get("presentationSlug"))
        if not presentation or session.get("isHidden") or session.get("status") not in (None, "ONSALE", "SOLDOUT"):
            continue
        show = presentation.get("show") or {}
        event = presentation.get("event") or {}
        series = (presentation.get("primaryCollectionSlug") or "").replace("-", " ").title()
        hero = (show.get("landscapeHeroImage") or {}).get("uri")
        url = "%s/show/%s" % (source.get("site", "https://drafthouse.com/los-angeles"), show.get("slug", presentation["slug"]))
        venue = venue_for.get(session.get("cinemaId"), source.get("venue"))
        if not venue:
            continue
        events.append({
            "venue": venue,
            "venue_info": info.get(session.get("cinemaId")),
            "title": clean_text(event.get("title") or show.get("title")),
            "tour": series or None,
            "start": datetime.fromisoformat(session["showTimeClt"]),
            "url": url,
            "ticket_url": url,
            "image": hero,
            "sold_out": session.get("status") == "SOLDOUT",
        })
    return events


def ticketweb_index(source, fetch, today):
    """Some TicketWeb sites list every upcoming show in their search box data,
    as "Title MM/DD" with a link. There are no times, so they show as TBA."""
    events = []
    pattern = re.compile(r'EventData\.events\.push\(\{"value"\s*:\s*"(.*?)\s+(\d{1,2})/(\d{1,2})"\s*,.*?"url"\s*:\s*"([^"]+)"', re.S)
    for title, month, day, url in pattern.findall(fetch(source["url"])):
        month, day = int(month), int(day)
        if not (1 <= month <= 12 and 1 <= day <= 31):
            continue
        events.append({
            "venue": source["venue"],
            "title": clean_text(title.encode().decode("unicode_escape", "ignore") if "\\u" in title else title),
            "start": combine(date(infer_year(month, day, today), month, day), None),
            "url": url,
            "ticket_url": url,
        })
    return events


def seetickets_whitelabel(source, fetch, today):
    """A See Tickets white-label calendar (wl.seetickets.us/<key>), as Largo uses.
    The grid comes 12 at a time and later pages need the session cookie the first page sets;
    the grid has no times, so each event page is read for its start time."""
    import http.cookiejar
    from scrape import USER_AGENT
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))

    def get(url):
        request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        with opener.open(request, timeout=30) as response:
            return response.read().decode("utf-8", "ignore")

    key = source["key"]
    first = get("https://wl.seetickets.us/" + key)
    profile = re.search(r"ProfileID=(\d+)", first)
    total = re.search(r"#mainheadertotal'\)\.html\('(\d+)'", first)
    pages = [first]
    if profile and total:
        base = ("https://wl.seetickets.us/wafform.aspx?_act=Search&_tab=Event&_sea=WhiteLabelEventSearchNdV3&_sft=0"
                "&ProfileID=%s&WhiteLabelKey=%s&IsProfilePage=1&IsWhiteLabelPage=1&CurrentTab=all&FetchSize=12&AJAX=1"
                % (profile.group(1), key))
        for offset in range(12, min(int(total.group(1)), 240), 12):
            pages.append(get(base + "&_lfv=%d" % offset))
    seen, events = set(), []
    for page in pages:
        for card in re.split(r'<div id="li\d+" class="search-event">', page)[1:]:
            link = re.search(r'href="(/event/[^"]+)"', card)
            name = re.search(r'class="hover-name">([^<]+)<', card)
            day = re.search(r'aria-label="Buy tickets for .*? on (\w+ \d+ \d{4})"', card)
            if not (link and name and day) or link.group(1) in seen:
                continue
            seen.add(link.group(1))
            when = datetime.strptime(day.group(1), "%B %d %Y").date()
            if when < today:
                continue
            url = "https://wl.seetickets.us" + link.group(1).replace("&amp;", "&")
            title = clean_text(name.group(1))
            start = combine(when, None)
            try:
                stamp = re.search(r'itemprop="startDate" datetime="([\d-]+T[\d:]+)"', fetch(url))
                if stamp:
                    start = datetime.fromisoformat(stamp.group(1))
            except Exception:
                pass
            image = re.search(r'<img src="([^"]+)"', card)
            events.append({
                "venue": source["venue"],
                "title": title,
                "artists": parse_artists(title),
                "start": start,
                "url": url,
                "ticket_url": url,
                "image": image.group(1) if image else None,
            })
    return events


def seetickets_list(source, fetch, today):
    """The SeeTickets WordPress listing, used by the Chapel, Thee Stork Club and others."""
    events = []
    for card in fetch(source["url"]).split("seetickets-list-event-container")[1:]:
        # Some sites (Tulips) leave the link unquoted.
        title = re.search(r'class="[^"]*\btitle"[^>]*>\s*<a href=["\']?([^"\'\s>]+)["\']?[^>]*>(.*?)</a>', card, re.S)
        day = re.search(r'class="[^"]*\bdate"[^>]*>([^<]+)<', card)
        if not (title and day):
            continue
        when = parse_month_day(day.group(1), today)
        if not when:
            continue
        show = re.search(r'see-showtime[^>]*>([^<]+)<', card)
        doors = re.search(r'see-doortime[^>]*>([^<]+)<', card)
        headliner = re.search(r'class="[^"]*headliners"[^>]*>([^<]+)<', card)
        support = re.search(r'Supporting Talent:\s*([^<]+)<', card)
        image = re.search(r'<img[^>]+src="([^"]+)"', card)
        age = re.search(r'class="ages">([^<]+)<', card)
        price = re.search(r'class="price">([^<]+)<', card)
        names = parse_artists(clean_text(headliner.group(1)) if headliner else clean_text(title.group(2)))
        if support:
            names += parse_artists(clean_text(support.group(1)))
        doors_clock = parse_clock(doors.group(1)) if doors else None
        events.append({
            "venue": source["venue"],
            "title": clean_text(title.group(2)),
            "artists": names,
            "start": combine(when, parse_clock(show.group(1)) if show else None),
            "doors": combine(when, doors_clock) if doors_clock else None,
            "url": title.group(1).replace("&amp;", "&"),
            "ticket_url": title.group(1).replace("&amp;", "&"),
            "image": image.group(1) if image else None,
            "age": clean_text(age.group(1)) if age else None,
            "price": clean_text(price.group(1)) if price else None,
        })
    return events


def webflow_shows(source, fetch, today):
    """Webflow venue sites list shows as collection items. `card`, `title` and
    `date` in the source say which class names this site uses."""
    page = fetch(source["url"])
    events = []
    for card in page.split(source["card"])[1:]:
        # `link` names the ticket links on sites that aren't Webflow but lay shows out the same way (Etix venues).
        link = re.search(r'href="([^"]*(?:%s)[^"]*)"' % source.get("link", r"/shows?/|tixr\.com|/events?/"), card)
        title = re.search(r'class="[^"]*%s[^"]*"[^>]*>(?:<div>)?([^<]+)<' % source["title"], card) if source.get("title") else None  # Taffeta wraps it in a <div>
        if source.get("heading") and not title:
            # Opendate cards put a "SOLD OUT" badge in a <strong> ahead of the title's.
            title = next((m for m in re.finditer(r'<%s[^>]*>\s*(?:<a[^>]*>)?([^<]+)<' % source["heading"], card)
                          if not re.fullmatch(r"\s*(sold[\s-]*out|cancell?ed|postponed|low tickets)!?\s*", m.group(1), re.I)), None)
        text = clean_text(card)
        # Buskirk-Chumley prints "12 December" but its links end "december-12-2026".
        when = parse_month_day(text, today) or (link and parse_month_day(link.group(1).replace("-", " "), today))
        if not (link and when):
            continue
        if source.get("title_in_link") and not title:
            title = re.search(r'href="%s"[^>]*>([^<]+)<' % re.escape(link.group(1)), card)
        name = clean_text(title.group(1)) if title else None
        if not name:
            # The UC Theatre names shows only in the link: /shows/rexx-life-raj-14-nov
            slug = re.sub(r"-\d{1,2}-[a-z]{3}$", "", link.group(1).rstrip("/").split("/")[-1])
            name = slug.replace("-", " ").title()
        clocks = re.findall(r"\b\d{1,2}(?::\d{2})?\s*[ap]\.?m\b", text, re.I)
        # PhilaMOCA prints "Show: 7:30" and keeps the 24-hour time in a datetime attribute.
        clocks = clocks or ["%d:%s %s" % ((int(h) - 1) % 12 + 1, m, "pm" if int(h) >= 12 else "am")
                            for h, m in re.findall(r'datetime="(\d{1,2}):(\d{2})"', card)]
        if source.get("first_clock"):
            # Music Box lists the showtime first and "Doors open" after it.
            clocks = clocks[:1]
        image = re.search(r'url\((?:&quot;|")?(https://[^&")]+)', card) or re.search(r'<img[^>]+src="(https://[^"]+)"', card)
        url = urllib.parse.urljoin(source["url"], link.group(1))
        events.append({
            "venue": source["venue"],
            "title": name,
            "start": combine(when, parse_clock(clocks[-1]) if clocks else None),
            "doors": combine(when, parse_clock(clocks[0])) if len(clocks) > 1 else None,
            "url": url,
            "ticket_url": url,
            "image": image.group(1) if image else None,
            "sold_out": "sold out" in text.lower() and "w-condition-invisible" not in card[:400],
        })
    return events


def dated_cards(source, fetch, today):
    """Sites whose show cards carry a machine-readable date. The source names the
    card marker and title class; dates come from a datetime or content attribute."""
    events = []
    for card in re.split(source["card"], fetch(source["url"]))[1:]:
        stamp = re.search(r'(?:datetime|content)="([^"]*\d{4}[^"]*)"', card)
        title = re.search(r'class="[^"]*%s[^"]*"[^>]*>(.*?)</' % source["title"], card, re.S)
        link = re.search(r'href="(https?://[^"]+)"', card)
        if not (stamp and title):
            continue
        start = parse_iso(stamp.group(1))
        if not start:
            try:
                start = datetime.strptime(re.sub(r"\s+", " ", stamp.group(1)).strip().upper(), "%B %d, %Y %I:%M%p")
            except ValueError:
                day = parse_month_day(stamp.group(1), today)
                start = combine(day, parse_clock(stamp.group(1))) if day else None
        if not start:
            continue
        room = re.search(r'class="room-tag[^"]*">([^<]+)<', card)
        image = re.search(r'<img[^>]+src="(https://[^"]+)"', card)
        venue = source["venue"]
        if room and source.get("rooms"):
            venue = source["rooms"].get(clean_text(room.group(1)), venue)
        events.append({
            "venue": venue,
            "title": clean_text(title.group(1)),
            "start": start,
            "url": link.group(1) if link else source["url"],
            "ticket_url": link.group(1) if link else source["url"],
            "image": image.group(1) if image else None,
            "sold_out": "sold-out" in card[:300] or "sold out" in clean_text(card[:600]).lower(),
        })
    return events


def bampfa(source, fetch, today):
    """The Berkeley Art Museum and Pacific Film Archive calendar."""
    events = []
    for card in fetch(source["url"]).split('class="calendar-event"')[1:]:
        day = re.search(r'popupboxthing-date">([^<]+)<', card)
        clock = re.search(r'popupboxthing-time">([^<]+)<', card)
        title = re.search(r'class="title">\s*<a href="([^"]+)">(.*?)</a>', card, re.S)
        if not (day and title):
            continue
        try:
            when = datetime.strptime(clean_text(day.group(1)), "%A, %B %d, %Y").date()
        except ValueError:
            continue
        image = re.search(r"<img src='([^']+)'", card)
        url = urllib.parse.urljoin(source["url"], title.group(1))
        # The museum's tours and talks share this calendar; only films are kept.
        if not ("director" in card or "cb_person" in card):
            continue
        events.append({
            "venue": source["venue"],
            "title": clean_text(title.group(2)),
            "category": "film",
            "start": combine(when, parse_clock(clock.group(1)) if clock else None),
            "url": url,
            "ticket_url": url,
            "image": image.group(1) if image else None,
        })
    return events


def roxie(source, fetch, today):
    """The Roxie's month grid: one cell per day, each film with its showtimes."""
    page = fetch(source["url"])
    # The grid opens on the current month.
    month_number, year = today.month, today.year
    events = []
    for cell in re.split(r'<td class="', page)[1:]:
        if cell.startswith("past-day"):
            continue
        number = re.search(r'calendar-day">(\d{1,2})<', cell)
        if not number:
            continue
        try:
            day = date(year, month_number, int(number.group(1)))
        except ValueError:
            continue
        for film in cell.split('<span class="film">')[1:]:
            title = re.search(r'film-title">(.*?)</p>', film, re.S)
            link = re.search(r'href="([^"]+)"', film)
            if not title:
                continue
            for clock in re.findall(r'film-showtime"[^>]*>([^<]+)<', film):
                events.append({
                    "venue": source["venue"],
                    "title": clean_text(title.group(1)),
                    "start": combine(day, parse_clock(clock)),
                    "url": link.group(1).replace("&#038;", "&") if link else source["url"],
                    "ticket_url": link.group(1).replace("&#038;", "&") if link else source["url"],
                })
    return events


def punchup(source, fetch, today):
    """Comedy clubs whose site is run by Punchup (The Comedy Chateau). The calendar page carries its
    shows, with local start times, in the data its scripts load from."""
    page = "".join(json.loads('"%s"' % part) for part in
                   re.findall(r'self\.__next_f\.push\(\[1,"((?:[^"\\]|\\.)*)"\]\)', fetch(source["url"]), re.S))
    events, seen = [], set()
    decoder = json.JSONDecoder()
    for found in re.finditer(r'\{"id":"[0-9a-f-]{36}","created_at":', page):
        try:
            item, _ = decoder.raw_decode(page, found.start())
        except ValueError:
            continue
        if not item.get("datetime") or not item.get("title") or item["id"] in seen or item.get("deleted_at"):
            continue
        seen.add(item["id"])
        comedian = (item.get("comedian") or {}).get("display_name")
        events.append({
            "venue": source["venue"],
            "title": clean_text(html.unescape(item["title"])),
            "start": datetime.fromisoformat(item["datetime"][:19]),
            "artists": [comedian] if comedian else None,
            "url": source["url"],
            "ticket_url": item.get("ticket_link") or source["url"],
            "image": item.get("poster_img"),
            "sold_out": bool(item.get("is_sold_out")),
        })
    return events


def yoshis(source, fetch, today):
    """Yoshi's Oakland. The events page has every night of each run but no times; the home page
    labels each show with its first night's date, time and ticket link."""
    times, tickets = {}, {}
    for card in fetch(source["url"]).split('class="event-indv"')[1:]:
        label = re.search(r'<h3><a\s+aria-label="[^"]* - (\d{1,2}:\d{2}\s*[AP]M) - Buy Tickets"\s+href="([^"]+)"', card)
        if label:
            times.setdefault(label.group(2), parse_clock(label.group(1)))
        link = re.search(r'href="(https://yoshis\.com/events/[^"]+)"', card)
        ticket = re.search(r'href="(https://www\.etix\.com/[^"]+)"', card)
        if link and ticket:
            tickets.setdefault(link.group(1), ticket.group(1))
    time.sleep(1)
    events, seen = [], {}
    for card in fetch(urllib.parse.urljoin(source["url"], "/events/")).split("<li")[1:]:
        found = re.search(r'class="date">\s*(\w+ \d{1,2}, \d{4})</p>\s*<h2>\s*<a\s+href="([^"]+)"[^>]*>(.*?)</a>', card, re.S)
        if not found:
            continue
        day, link = datetime.strptime(found.group(1), "%B %d, %Y").date(), found.group(2)
        image = re.search(r'<img\s+src="([^"]+)"', card)
        image = urllib.parse.urljoin(source["url"], image.group(1)) if image else None
        # Some nights are listed twice, with and without the picture.
        if (day, link) in seen:
            seen[day, link]["image"] = seen[day, link]["image"] or image
            continue
        title = clean_text(re.sub(r"<[^>]+>", "", html.unescape(found.group(3))))
        seen[day, link] = {
            "venue": source["venue"],
            "title": string.capwords(title) if title.isupper() else title,
            "start": combine(day, times.get(link)),
            "url": link,
            "ticket_url": tickets.get(link, link),
            "image": image,
            "sold_out": "/sold-out/" in link,
        }
        events.append(seen[day, link])
    return events


def la_opera(source, fetch, today):
    """LA Opera lists its productions on the calendar page; each production's
    page carries JSON-LD for every performance."""
    calendar = fetch(source["url"])
    paths = list(dict.fromkeys(re.findall(r'"(/performances/\d{4}-\d{2}/[^"]+)"', calendar)))
    if not paths:
        raise ValueError("no productions found")
    events = []
    for path in paths:
        page_url = urllib.parse.urljoin(source["url"], path)
        for item in json_ld_events(fetch(page_url)):
            start = parse_iso(item.get("startDate"))
            if not start:
                continue
            events.append({
                "venue": source["venue"],
                "title": clean_text(item["name"]),
                "start": start,
                "url": page_url,
                "ticket_url": page_url,
                "image": "https:" + item["image"] if str(item.get("image", "")).startswith("//") else image_url(item.get("image")),
            })
        time.sleep(1)
    return events


def geffen(source, fetch, today):
    """The Geffen Playhouse month calendar: each day lists its plays and showtimes.
    This month and next are fetched."""
    events = []
    following = date(today.year + (today.month == 12), today.month % 12 + 1, 1)
    pages = [source["url"], "%s?year=%d&month=%d" % (source["url"], following.year, following.month)]
    for url in pages:
        page = fetch(url)
        for day_html in page.split("class='visuallyhidden'>")[1:]:
            when = re.match(r"\w+, (\w+ \d{1,2}, \d{4})", day_html)
            if not when:
                continue
            day = datetime.strptime(when.group(1), "%B %d, %Y").date()
            body = day_html.split("</li>", 1)[0]
            for block in body.split("performance-title'>")[1:]:
                title = clean_text(block.split("<", 1)[0])
                for link, clock in re.findall(r"performance-showtime[^']*' href='([^']+)'>([^<]+)<", block):
                    events.append({
                        "venue": source["venue"],
                        "title": title,
                        "start": combine(day, parse_clock(clock)),
                        "url": link,
                        "ticket_url": link,
                    })
    if not events:
        raise ValueError("no performances found")
    unique = {(e["title"], e["start"]): e for e in events}
    return list(unique.values())


CAP_UCLA_VENUES = {"Royce Hall": "royce-hall", "The Nimoy": "the-nimoy", "Freud Playhouse": "freud-playhouse"}


def cap_ucla(source, fetch, today):
    """UCLA's Center for the Art of Performance. A short run (Nov 12 - Nov 14)
    becomes one show per night at the listed time."""
    events = []
    for row in fetch(source["url"]).split('class="views-row')[1:]:
        link = re.search(r'href="(/event/[^"]+)"', row) or re.search(r'href="(/event/[^"]+)"', row)
        times = re.findall(r'<time datetime="([^"]+)">', row)
        artist = re.search(r'event-artist"><div class="field-content">(.*?)</div>', row, re.S)
        venue = re.search(r'event-venue"><div class="field-content">(.*?)</div>', row, re.S)
        kind = re.search(r'event-type"><div class="field-content">(.*?)</div>', row, re.S)
        genre = re.search(r'event-genre"><div class="field-content">(.*?)</div>', row, re.S)
        clock = re.search(r"\|\s*(\d{1,2}(?::\d{2})?\s*[ap]m)", row)
        if not (times and artist and venue):
            continue
        kind_text = clean_text(kind.group(1)) if kind else ""
        if "K–12" in kind_text or "K-12" in kind_text:
            continue
        venue_name = clean_text(venue.group(1))
        first = datetime.fromisoformat(times[0].rstrip("Z")).date()
        last = datetime.fromisoformat(times[-1].rstrip("Z")).date()
        # Times are written in UTC; a 4:00 UTC stamp is the evening before in LA.
        if times[0].endswith("T04:00:00"):
            first = date.fromordinal(first.toordinal() - 1)
            last = date.fromordinal(last.toordinal() - 1)
        genres = clean_text(genre.group(1)) if genre else ""
        category = "theater" if re.search(r"theater|dance|opera", genres, re.I) else "music" if re.search(r"music|jazz|classical", genres, re.I) else None
        url = urllib.parse.urljoin(source["url"], link.group(1)) if link else source["url"]
        image = re.search(r'<img[^>]+src="([^"]+)"', row)
        for offset in range(min((last - first).days, 14) + 1):
            day = date.fromordinal(first.toordinal() + offset)
            events.append({
                "venue": CAP_UCLA_VENUES.get(venue_name, slugify(venue_name)),
                "venue_info": {"name": venue_name},
                "category": category,
                "title": clean_text(artist.group(1)),
                "start": combine(day, parse_clock(clock.group(1)) if clock else None),
                "url": url,
                "ticket_url": url,
                "image": urllib.parse.urljoin(source["url"], image.group(1)) if image else None,
            })
    return events


def wix_events(source, fetch, today):
    """Wix sites' event list widget (Sam First)."""
    events = []
    for item in fetch(source["url"]).split('data-hook="event-list-item"')[1:]:
        title = re.search(r'data-hook="ev-list-item-title"[^>]*>([^<]+)<', item)
        when = re.search(r'data-hook="date"[^>]*>([^<]+)<', item)
        link = re.search(r'href="(https?://[^"]+/events?/[^"]+)"', item)
        if not (title and when):
            continue
        day = parse_month_day(when.group(1), today)
        if not day:
            continue
        image = re.search(r'<img src="([^"]+)"', item)
        url = link.group(1) if link else source["url"]
        name = clean_text(title.group(1))
        events.append({
            "venue": source["venue"],
            "title": name,
            "start": combine(day, parse_clock(when.group(1))),
            "url": url,
            "ticket_url": url,
            "image": image.group(1) if image else None,
        })
    if not events:
        raise ValueError("no Wix events found")
    return events


COLBURN_SKIP = re.compile(r"master class|forum|audition|rehearsal|recital hour|jury|studio class|open house|lecture", re.I)


def colburn(source, fetch, today):
    """Colburn School's month calendar (Zipper Hall and friends), concerts only."""
    events = []
    for day_html in fetch(source["url"]).split('em-cal-day-date')[1:]:
        when = re.search(r'data-date="(\d{4}-\d{2}-\d{2})"', day_html)
        if not when:
            continue
        day = date.fromisoformat(when.group(1))
        for clock, url, title in re.findall(r'<div>([^<-]+?)\s*-\s*<a href="([^"]+)">([^<]+)</a>', day_html):
            name = clean_text(title)
            if COLBURN_SKIP.search(name):
                continue
            events.append({
                "venue": source["venue"],
                "title": name,
                "start": combine(day, parse_clock(clock)),
                "url": url,
                "ticket_url": url,
            })
    return events


def spektrix(source, fetch, today):
    """Spektrix's public API: every performance, and which hall's seating plan
    it uses (Los Angeles Ballet tours the Dolby, Royce Hall, the Wallis...)."""
    base = "https://system.spektrix.com/%s/api/v3/" % source["client"]
    names = {e["id"]: e["name"] for e in json.loads(fetch(base + "events"))}
    halls = {}
    events = []
    for item in json.loads(fetch(base + "instances?startFrom=" + today.isoformat())):
        if item.get("cancelled") or item["event"]["id"] not in names:
            continue
        plan = item.get("planId")
        if plan and plan not in halls:
            try:
                halls[plan] = json.loads(fetch(base + "plans/" + plan))["name"]
            except Exception:
                halls[plan] = None
        hall = re.sub(r"^The Wallis\s*:\s*", "", halls.get(plan) or "") or None
        # Plans named after a company's own rooms ("Theater 3") mean its home venue.
        if hall and source.get("rooms") and re.match(source["rooms"], hall, re.I):
            hall = None
        hall_slug = slugify(hall) if hall else source["venue"]
        title = re.sub(r"\s+20\d\d$", "", names[item["event"]["id"]])
        events.append({
            "venue": hall_slug,
            "venue_info": {"name": hall} if hall else None,
            "title": "%s: %s" % (source["presenter"], title) if source.get("presenter") else title,
            "start": parse_iso(item["start"]),
            "url": source.get("site"),
            "ticket_url": source.get("site"),
        })
    return events


def json_ld_cards(source, fetch, today):
    """Listings where each card carries its own JSON-LD with only a date, and
    the showtime is printed beside it (the Ha Ha Comedy Club)."""
    events = []
    for card in fetch(source["url"]).split(source["card"])[1:]:
        items = list(json_ld_events(card))
        if not items or not items[0].get("startDate"):
            continue
        item = items[0]
        day = parse_iso(item["startDate"])
        if not day:
            continue
        text = clean_text(re.sub(r"<script.*?</script>", " ", card, flags=re.S))
        clock = parse_clock(text)
        events.append({
            "venue": source["venue"],
            "title": html.unescape(item["name"]),
            "start": combine(day.date(), clock) if clock else day,
            "ticket_url": offer_url(item.get("offers")) or item.get("url"),
            "image": image_url(item.get("image")),
            "cancelled": "Cancelled" in str(item.get("eventStatus")),
        })
    return events


def eventcalendarapp(source, fetch, today):
    """Event Calendar App widgets (Velour). The widget's public feed takes the account id and widget
    id from the venue page's embed code ("window.eventCalId=10761", data-widgetuuid). It opens on the
    page holding today's shows and links each next page; times come in the venue's local clock."""
    url = "https://api.eventcalendarapp.com/events?id=%s&widgetUuid=%s" % (source["account"], source["widget"])
    events = []
    for number in range(source.get("pages", 12)):
        if number:
            time.sleep(1)
        data = json.loads(fetch(url))
        for item in data.get("events") or []:
            start = datetime.fromisoformat(item["timezoneStart"][:16])
            if start.date() < today or item.get("isAllDayEvent"):
                continue
            events.append({
                "venue": source["venue"],
                "title": clean_text(html.unescape(item.get("summary") or "")),
                "start": start,
                "url": item.get("url"),
                "ticket_url": item.get("ticketsLink") or item.get("url"),
                "image": item.get("image") or item.get("thumbnail"),
            })
        url = (data.get("pages") or {}).get("nextPage")
        if not url:
            break
    return events


def vbotickets(source, fetch, today):
    """VBO Tickets box offices (Esther's Follies). The embed's start page (plugin.vbotickets.com/plugin/
    loadplugin?siteid=...) hands out a visitor session, and the calendar view's feed lists every
    performance with its local start time. The per-show checkout pages sit under /v5.0/, which
    robots.txt disallows, so links go to the venue's own tickets page."""
    start_page = fetch("https://plugin.vbotickets.com/plugin/loadplugin?siteid=%s&page=ListEvents" % source["site_id"])
    session = re.search(r'(?:[?&]s=|"userSessionID".*?value: ")([0-9a-f-]{36})', start_page, re.S).group(1)
    last = today + timedelta(days=source.get("days", 75))
    query = urllib.parse.urlencode({"startDate": today.strftime("%A, %B %d, %Y"),
                                    "endDate": last.strftime("%A, %B %d, %Y"), "s": session})
    time.sleep(1)
    events = []
    for item in json.loads(fetch("https://plugin.vbotickets.com/Plugin/events/loadcalendar?" + query)):
        start = datetime.fromisoformat(item["eventDate"][:16])
        if start.date() < today or not item.get("eventDateIsActive", True) \
                or re.search(r"cancel|closed|postpone", item.get("eventDateStatus") or "", re.I):
            continue
        events.append({
            "venue": source["venue"],
            "title": clean_text(html.unescape(item.get("eventName") or "").replace("`", "'")),
            "start": start,
            "url": source["url"],
            "ticket_url": source["url"],
            "image": item.get("picture") or None,
        })
    return events


def lz_decompress_utf16(text):
    """LZ-String's decompressFromUTF16: each character carries 15 bits, offset by 32."""
    if not text:
        return ""
    data = [ord(c) - 32 for c in text]
    state = {"value": data[0], "position": 16384, "index": 1}

    def bits(count):
        result, power = 0, 1
        while power != 1 << count:
            bit = state["value"] & state["position"]
            state["position"] >>= 1
            if not state["position"]:
                state["position"] = 16384
                state["value"] = data[state["index"]] if state["index"] < len(data) else 0
                state["index"] += 1
            if bit:
                result |= power
            power <<= 1
        return result

    dictionary = {}
    enlarge_in, dict_size, num_bits = 4, 4, 3
    kind = bits(2)
    if kind == 2:
        return ""
    w = chr(bits(8 if kind == 0 else 16))
    dictionary[3] = w
    result = [w]
    while state["index"] <= len(data):
        code = bits(num_bits)
        if code in (0, 1):
            dictionary[dict_size] = chr(bits(8 if code == 0 else 16))
            code = dict_size
            dict_size += 1
            enlarge_in -= 1
        elif code == 2:
            return "".join(result)
        if enlarge_in == 0:
            enlarge_in = 1 << num_bits
            num_bits += 1
        if code in dictionary:
            entry = dictionary[code]
        elif code == dict_size:
            entry = w + w[0]
        else:
            raise ValueError("bad LZ-String data")
        result.append(entry)
        dictionary[dict_size] = w + entry[0]
        dict_size += 1
        enlarge_in -= 1
        w = entry
        if enlarge_in == 0:
            enlarge_in = 1 << num_bits
            num_bits += 1
    raise ValueError("LZ-String data ended early")


def styled_calendar(source, fetch, today):
    """Styled Calendar embeds (The Vortex). The widget's feed holds the whole Google Calendar behind
    it, LZ-String packed; repeating entries keep their RRULE and are expanded here. Google's own
    ical address for such calendars is disallowed by its robots.txt; this feed has none."""
    data = json.loads(fetch("https://embed.styledcalendar.com/api/get-styled-calendar-events-data/?styledCalendarId=%s"
                            % source["calendar"]))
    last = today + timedelta(days=source.get("days", 90))
    events = []
    for packed in data.get("compressedEventsAndIds") or []:
        for item in json.loads(lz_decompress_utf16(packed.get("compressedEvents")) or "[]"):
            if item.get("allDay") or not item.get("start") or "T" not in item["start"]:
                continue
            start = datetime.fromisoformat(item["start"][:19])  # local wall time
            rule = next((r[6:] for r in item.get("recurrence") or [] if r.startswith("RRULE:")), None)
            if rule:
                skipped = {date.fromisoformat(d[:10]) for d in item.get("exdate") or []}
                for line in item.get("recurrence") or []:
                    if line.startswith("EXDATE"):
                        skipped |= {datetime.strptime(d[:8], "%Y%m%d").date() for d in line.split(":", 1)[1].split(",")}
                starts = [start.replace(year=d.year, month=d.month, day=d.day)
                          for d in ical_repeats(start, rule, skipped, today, last)]
            else:
                starts = [start] if today <= start.date() <= last else []
            for moment in starts:
                events.append({
                    "venue": source["venue"],
                    "title": clean_text(html.unescape(item.get("title") or "")),
                    "start": moment,
                    "url": source["url"],
                    "ticket_url": source.get("ticket_url") or source["url"],
                })
    return events


SEATENGINE_QUERY = """query EventsList($venue_uuid: UUID4!, $start_date: String!, $end_date: String!) {
  eventsList(venueUuid: $venue_uuid, startDate: $start_date, endDate: $end_date) {
    events { name image_url page { path } shows { start_date_time cancelled_at status } } } }"""


def seatengine_storefront(source, fetch, today):
    """Seat Engine's newer React storefront (The Comedy Studio). The page's /env.js names the venue,
    and the storefront reads its shows from Seat Engine's public GraphQL service, in UTC."""
    from scrape import USER_AGENT
    site = source["url"].rstrip("/")
    venue_uuid = re.search(r'"venue_uuid":"([0-9a-f-]{36})"', fetch(site + "/env.js")).group(1)
    body = json.dumps({"query": SEATENGINE_QUERY, "variables": {
        "venue_uuid": venue_uuid, "start_date": today.isoformat(),
        "end_date": (today + timedelta(days=180)).isoformat()}}).encode()
    request = urllib.request.Request("https://services.seatengine.com/api/v3/public", data=body,
                                     headers={"Content-Type": "application/json", "User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=30) as response:
        items = json.loads(response.read())["data"]["eventsList"]["events"]
    events = []
    for item in items:
        title = clean_text(item.get("name") or "")
        url = site + ((item.get("page") or {}).get("path") or "/events")
        for show in item.get("shows") or []:
            if show.get("cancelled_at") or not show.get("start_date_time"):
                continue
            start = datetime.fromisoformat(show["start_date_time"][:19]).replace(tzinfo=timezone.utc)
            events.append({
                "venue": source["venue"],
                "title": title,
                "artists": parse_artists(title),
                "start": start,
                "url": url,
                "ticket_url": url,
                "image": item.get("image_url"),
            })
    return events


def seatengine(source, fetch, today):
    """Comedy clubs on SeatEngine (The Comedy Chateau). Each show lists its showtimes."""
    events = []
    for card in fetch(source["url"]).split("event-list-item")[1:]:
        title = re.search(r'class="el-header"><a href="([^"]+)">(.*?)</a>', card, re.S)
        if not title:
            continue
        image = re.search(r'<img src="([^"]+)"', card)
        for when, show in re.findall(r'class="event-date">([^<]+)</h6>\s*<a[^>]+href="([^"]+)"', card):
            try:
                start = datetime.strptime(when.strip(), "%a %b %d %Y, %I:%M %p")
            except ValueError:
                continue
            events.append({
                "venue": source["venue"],
                "title": clean_text(title.group(2)),
                "start": start,
                "url": urllib.parse.urljoin(source["url"], title.group(1)),
                "ticket_url": urllib.parse.urljoin(source["url"], show),
                "image": image.group(1) if image else None,
            })
    return events


def stagey(source, fetch, today):
    """Small theaters that sell through Stagey (the Whitefire). The schedule
    page lists each performance under a dated heading."""
    events = []
    for block in re.split(r'<h4 class="my-0">', fetch(source["url"]))[1:]:
        match = re.match(r"\s*\w+, (\w+ \d{1,2}, \d{4}) \|\s*(\d{1,2}:\d{2} [AP]M)", block)
        title = re.search(r"<h2[^>]*>(.*?)</h2>", block, re.S)
        if not (match and title):
            continue
        link = re.search(r'href="([^"]*/projects/\d+)"', block)
        tickets = re.search(r'href="([^"]+)"[^>]*>\s*Buy Tickets', block)
        image = re.search(r'data-original="([^"]+)"', block)
        events.append({
            "venue": source["venue"],
            "title": clean_text(title.group(1)),
            "start": datetime.strptime("%s %s" % match.groups(), "%B %d, %Y %I:%M %p"),
            "url": urllib.parse.urljoin(source["url"], link.group(1)) if link else source["url"],
            "ticket_url": html.unescape(tickets.group(1)) if tickets else None,
            "image": image.group(1) if image else None,
        })
    return events


ONSTAGE411_GENRES = {"comedy": "comedy", "concert": "music", "music": "music", "other": None}


def onstage411(source, fetch, today):
    """Small theaters that sell through OnStage411 (the Hudson Theatres). The theater's show
    list links each show; each show has a month calendar with one ticket link per performance.
    Invitation-only events are skipped."""
    base = "https://www.onstage411.com/newsite/show/"
    listing = fetch(source["url"])
    shows = list(dict.fromkeys(re.findall(r'play_info\.asp\?show_id=(\d+)', listing)))
    events = []
    for show in shows[: source.get("max_shows", 25)]:
        skin = "&skin_show_id=32." + show
        time.sleep(1)
        info = fetch(base + "play_info.asp?show_id=" + show + skin)
        title = re.search(r'class="head">(.*?)</span>', info, re.S)
        if not title or re.search(r"invitation[- ]only|private event", info, re.I):
            continue
        genre = re.search(r'mediumtextboldgrey">\(([^)]+)\)', info)
        genre = genre.group(1).strip().lower() if genre else ""
        price = re.search(r'BUY TICKETS</a>\s*<BR>\s*(\$\d+(?:\.\d{2})?)', info, re.I)
        image = re.search(r'og:image" content="([^"]+)"', info)
        url = base + "play_info.asp?show_id=" + show + skin
        page = fetch(base + "play_calendar.asp?show_id=" + show + skin)
        # The calendar opens on the run's first month; follow "next" while months have shows.
        for _ in range(source.get("months", 8)):
            heading = re.search(r'mediumtextboldgreen">(\w+) (\d{4})<', page)
            if not heading:
                break
            month, year = MONTHS[heading.group(1)[:3].lower()], int(heading.group(2))
            found = 0
            for cell in re.split(r'<div align="right"><strong>', page)[1:]:
                day = int(re.match(r"(\d+)", cell).group(1))
                cell = cell.split("</td>")[0]
                # One price wraps the time in its ticket link; several list a link per price after it.
                for match in re.finditer(r'calendartext1">(\d{1,2}:\d{2})', cell):
                    clock = match.group(1)
                    wrapped = re.search(r'href="([^"]+)"><span class = "$', cell[:match.start()])
                    after = re.search(r'href="([^"]+)"', cell[match.end():])
                    link = wrapped.group(1) if wrapped else (after.group(1) if after else url)
                    hour, minute = map(int, clock.split(":"))
                    # Times carry no am/pm; shows here run from midday into the evening.
                    start = datetime(year, month, day, hour + 12 if hour < 11 else hour, minute)
                    found += 1
                    if start.date() < today:
                        continue
                    events.append({
                        "venue": source["venue"],
                        "title": clean_text(title.group(1)),
                        "start": start,
                        "url": url,
                        "ticket_url": html.unescape(link),
                        "image": image.group(1) if image else None,
                        "category": ONSTAGE411_GENRES.get(genre),
                        "price": price.group(1) if price else None,
                        # Show titles here ("Chill Towards Enlightenment - A Stoke Seminar...")
                        # aren't lineups.
                        "artists": [],
                    })
            following = re.search(r'href="(\?request_month=[^"]+)">next<', page)
            if not following or (not found and (year, month) > (today.year, today.month)):
                break
            time.sleep(1)
            page = fetch(base + "play_calendar.asp" + html.unescape(following.group(1)))
    # A time listed twice (two price levels) is one performance.
    unique = {(e["title"], e["start"]): e for e in events}
    return list(unique.values())


MONTH_NAME = r"(?:jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec)[a-z]*\.?"
DAY_TEXT = MONTH_NAME + r"\s+\d{1,2}(?:st|nd|rd|th)?(?:,?\s+\d{4})?"
DATE_RANGE = re.compile(r"(%s)[\s|]*(?:–|—|-|to)[\s|]*(%s|\d{1,2},?\s+\d{4})" % (DAY_TEXT, DAY_TEXT), re.I)
THROUGH = re.compile(r"(?:through|thru|until|ends|closes)\s+(%s)" % DAY_TEXT, re.I)
ONE_DAY = re.compile(r"(%s)(?:\s*[|,·@]?\s*(\d{1,2}(?::\d{2})?\s*[ap]\.?m\.?))?" % DAY_TEXT, re.I)


def parse_day_text(text, today, year_hint=None):
    """'Nov 07, 2026', 'Sept 20, 2026', 'Sat Nov 7' and the like."""
    match = re.match(r"(%s)\s+(\d{1,2})(?:st|nd|rd|th)?(?:,?\s+(\d{4}))?" % MONTH_NAME, text.strip(), re.I)
    if not match:
        return None
    month = MONTHS.get(match.group(1)[:3].lower())
    day = int(match.group(2))
    year = int(match.group(3)) if match.group(3) else year_hint or infer_year(month, day, today)
    try:
        return date(year, month, day)
    except ValueError:
        return None


def card_title(card, source):
    if source.get("title"):
        match = re.search(source["title"], card, re.S)
        if match:
            return clean_text(match.group(1))
    match = (re.search(r"<h[1-6][^>]*>(.*?)</h[1-6]>", card, re.S) or re.search(r'aria-label="(?:Read more about )?([^"]+)"', card)
             or re.search(r'<img[^>]+alt="([^"]{3,})"', card))
    return clean_text(html.unescape(re.sub(r"<[^>]+>", " ", match.group(1)))) if match else None


# Museum listings mix in members' nights, donor receptions and rentals, which aren't open to the public.
MUSEUM_SKIP = re.compile(r"\bmembers?\b|leadership circle|patrons?\b|donors?\b|subscribe|private event|rentals?\b|school (group|tour)|teachers?\b|^(current )?exhibitions( at| on|$)|^on view$", re.I)


def museum_cards(source, fetch, today):
    """Museum listings. With "kind": "exhibition", each card is a show on view between
    two dates; otherwise each card is a dated program, talk or screening."""
    events = []
    exhibition = source.get("kind") == "exhibition"
    for card in fetch(source["url"]).split(source["card"])[1:]:
        title = card_title(card, source)
        if not title or MUSEUM_SKIP.search(title):
            continue
        # Cards split on their own link ('href="/exhibitions/') start with the rest of that link.
        if source["card"].startswith('href="'):
            link = re.match(r'([^"]*)"', source["card"][6:] + card)
        else:
            link = re.search(r'href="([^"#]+)"', card)
        image = re.search(r'<img[^>]+(?:data-src|src)="([^"]+)"', card)
        text = clean_text(re.sub(r"<[^>]+>", " | ", card))
        base = {
            "venue": source["venue"],
            "title": title,
            "url": urllib.parse.urljoin(source["url"], html.unescape(link.group(1))) if link else source["url"],
            "image": urllib.parse.urljoin(source["url"], html.unescape(image.group(1))) if image else None,
            "category": "museum",
        }
        base["ticket_url"] = base["url"]
        if exhibition:
            span = DATE_RANGE.search(text)
            if span:
                end_text = span.group(2)
                if re.match(r"\d", end_text):
                    end_text = span.group(1).split()[0] + " " + end_text
                end = parse_day_text(end_text, today)
                year = re.search(r"\d{4}", span.group(1))
                start = parse_day_text(span.group(1), today, int(year.group(0)) if year else (end.year if end else None))
                if start and end and start > end:
                    start = date(start.year - 1, start.month, start.day)
            else:
                through = THROUGH.search(text)
                start, end = None, parse_day_text(through.group(1), today) if through else None
            if not end or end < today or any(e["url"] == base["url"] for e in events):
                continue
            events.append(dict(base, start=datetime.combine(start or today, datetime.min.time()), end=end, exhibition=True))
            continue
        for match in ONE_DAY.finditer(text):
            day = parse_day_text(match.group(1), today)
            if not day or day < today:
                continue
            clock = parse_clock(match.group(2)) if match.group(2) else parse_clock(text[match.end():match.end() + 40])
            start = combine(day, clock) if clock else datetime.combine(day, datetime.min.time())
            if not any(e["title"] == title and e["start"] == start for e in events):
                events.append(dict(base, start=start))
            if not source.get("all_dates"):
                break
    return events


def json_ld_exhibitions(source, fetch, today):
    """Museums that publish ExhibitionEvent JSON-LD (the Getty). Shows listed on
    "elsewhere" pages (the Getty Villa) go to that venue."""
    elsewhere = {}
    for venue, url in (source.get("elsewhere") or {}).items():
        for path in re.findall(r'href="([^"]*/exhibitions/[^"/?#]+)', fetch(url)):
            elsewhere[path.rstrip("/").rsplit("/", 1)[-1]] = venue
    events = []
    for item in json_ld_events(fetch(source["url"])):
        end = parse_iso(item.get("endDate"))
        start = parse_iso(item.get("startDate"))
        if not (item.get("name") and end and start) or end.date() < today:
            continue
        slug = (item.get("url") or "").rstrip("/").rsplit("/", 1)[-1]
        events.append({
            "venue": elsewhere.get(slug, source["venue"]),
            "title": clean_text(html.unescape(item["name"]).replace("*", "")),
            "start": start,
            "end": end.date(),
            "exhibition": True,
            "url": item.get("url"),
            "ticket_url": item.get("url"),
            "image": image_url(item.get("image")),
            "category": "museum",
        })
    return events


ICAL_DAYS = {"MO": 0, "TU": 1, "WE": 2, "TH": 3, "FR": 4, "SA": 5, "SU": 6}


def astro_shows(source, fetch, today):
    """Venue sites built with Astro from their Opendate listings (Tuffy's Music Box): each page carries
    its shows as the props of an <astro-island>, in Astro's own [type, value] encoding."""
    def decode(value):
        if isinstance(value, list) and len(value) == 2 and isinstance(value[0], int):
            kind, inner = value
            if kind == 1 and isinstance(inner, list):
                return [decode(v) for v in inner]
            return decode(inner) if kind == 0 else inner
        if isinstance(value, dict):
            return {k: decode(v) for k, v in value.items()}
        if isinstance(value, list):
            return [decode(v) for v in value]
        return value

    def shows(value):
        if isinstance(value, dict):
            if value.get("title") and value.get("date"):
                yield value
            for v in value.values():
                yield from shows(v)
        elif isinstance(value, list):
            for v in value:
                yield from shows(v)

    events, seen = [], set()
    for props in re.findall(r'<astro-island[^>]*\sprops="([^"]*)"', fetch(source["url"])):
        try:
            data = decode(json.loads(html.unescape(props)))
        except ValueError:
            continue
        for item in shows(data):
            # Opendate's "date" is the doors time; "startTime", when given, is the show's.
            start = parse_iso(item.get("startTime") or item["date"])
            key = (item["title"], item["date"])
            if not start or key in seen or item.get("canceledAt") or item.get("isPrivate"):
                continue
            seen.add(key)
            link = item.get("publicTicketingUrl") or item.get("venuePermalink")
            events.append({
                "venue": source["venue"],
                "title": clean_text(html.unescape(item["title"])),
                "start": start,
                "url": item.get("venuePermalink") or link,
                "ticket_url": link,
                "image": item.get("image") if isinstance(item.get("image"), str) else None,
                "sold_out": bool(item.get("soldOut")),
            })
    return events


def etix_venue_page(source, fetch, today):
    """A venue site's show list built from Etix (Mississippi Studios and Polaris Hall share one): each
    card has the date, the title linked to Etix, the support acts and "Doors: 8PM / Show: 9 PM".
    "venue_id" keeps the cards of one room when a site lists several."""
    events, seen = [], set()
    for card in fetch(source["url"]).split('class="event__item')[1:]:
        room = re.search(r'data-venue-id="(\d+)"', card)
        if not room or (source.get("venue_id") and room.group(1) != str(source["venue_id"])):
            continue
        title = re.search(r'class="event-title">\s*<a href="([^"]+)"[^>]*>(.*?)</a>', card, re.S)
        day = re.search(r"<h5>\s*([A-Za-z]+, [A-Za-z]+ \d{1,2}, \d{4})", card)
        if not (title and day) or title.group(1) in seen:
            continue
        seen.add(title.group(1))
        base = datetime.strptime(day.group(1), "%A, %B %d, %Y")
        times = re.search(r'event-doors-showtime"[^>]*>([^<]*)', card)
        text = times.group(1) if times else ""
        show = re.search(r"Show:\s*(\d{1,2})(?::(\d{2}))?\s*([AP]M)", text, re.I)
        doors = re.search(r"Doors:\s*(\d{1,2})(?::(\d{2}))?\s*([AP]M)", text, re.I)

        def at(match):
            hour = int(match.group(1)) % 12 + (12 if match.group(3).upper() == "PM" else 0)
            return base.replace(hour=hour, minute=int(match.group(2) or 0))
        support = re.search(r"</h2>\s*<h4>\s*(.*?)\s*</h4>", card, re.S)
        image = re.search(r'class="event__image">\s*<img src="([^"]+)"', card)
        name = clean_text(html.unescape(re.sub(r"<[^>]+>", "", title.group(2))))
        sold = "event-status--sold-out" in card or bool(re.match(r"sold out\s*[:!-]", name, re.I))
        name = re.sub(r"^sold out\s*[:!-]\s*", "", name, flags=re.I)
        events.append({
            "venue": source["venue"],
            "title": name,
            "artists": [a.strip() for a in clean_text(html.unescape(support.group(1))).split(",") if a.strip()] if support else [],
            "start": at(show) if show else (at(doors) if doors else base),
            "doors": at(doors) if doors and show else None,
            "url": title.group(1),
            "ticket_url": title.group(1),
            "image": image.group(1) if image else None,
            "sold_out": sold,
        })
    return events


def events_api_list(source, fetch, today):
    """A venue's own JSON list of shows at /api/events (Holocene): title, start, doors, image, price."""
    events = []
    for item in json.loads(fetch(source["url"])):
        start = parse_iso(item.get("dateTime"))
        title = item.get("displayTitle") or item.get("name")
        if not (start and title):
            continue
        status = ((item.get("availability") or {}).get("status") or "").lower()
        events.append({
            "venue": source["venue"],
            "title": clean_text(html.unescape(title)),
            "start": start,
            "doors": parse_iso(item.get("doorsDateTime")),
            "url": item.get("ticketUrl") or source.get("site"),
            "ticket_url": item.get("ticketUrl"),
            "image": item.get("imageUrl"),
            "age": item.get("ageRestriction"),
            "price": item.get("priceDisplay"),
            "sold_out": "sold" in status,
            "cancelled": "cancel" in status,
        })
    return events


def wp_event_manager(source, fetch, today):
    """WordPress sites using WP Event Manager (The Royal Room): each listing card gives the title and
    "Thursday, December 10, 2026 @ 08:00 PM"."""
    events, seen = [], set()
    for card in fetch(source["url"]).split('class="event_listing ')[1:]:
        link = re.search(r'<a href="([^"]+)"', card)
        title = re.search(r'wpem-event-title">\s*<h3[^>]*>(.*?)</h3>', card, re.S)
        when = re.search(r'wpem-event-date-time-text">\s*([A-Za-z]+, [A-Za-z]+ \d{1,2}, \d{4})\s*(?:@\s*(\d{1,2}:\d{2}\s*[AP]M))?', card)
        if not (link and title and when) or link.group(1) in seen:
            continue
        seen.add(link.group(1))
        start = datetime.strptime(when.group(1), "%A, %B %d, %Y")
        if when.group(2):
            clock = datetime.strptime(when.group(2).replace(" ", ""), "%I:%M%p")
            start = start.replace(hour=clock.hour, minute=clock.minute)
        image = re.search(r'data-back="([^"]+)"', card)
        events.append({
            "venue": source["venue"],
            "title": clean_text(html.unescape(re.sub(r"<[^>]+>", "", title.group(1)))),
            "start": start,
            "url": link.group(1),
            "ticket_url": link.group(1),
            "image": image.group(1) if image else None,
        })
    return events


def month_grid(source, fetch, today):
    """A calendar drawn as month tables (529 in Atlanta): a "December 2026" heading, then cells
    holding the day of the month and each show's headliner and support. No times are given."""
    events = []
    page = fetch(source["url"])
    parts = re.split(r"<h[1-4][^>]*>\s*([A-Z][a-z]+ \d{4})\s*</h[1-4]>", page)
    for month, body in zip(parts[1::2], parts[2::2]):
        try:
            first = datetime.strptime(month, "%B %Y")
        except ValueError:
            continue
        for cell in body.split("<td")[1:]:
            day = re.search(r'day-of-month">(\d{1,2})<', cell)
            if not day:
                continue
            for item in cell.split('class="event-item"')[1:]:
                headliners = [clean_text(h) for h in re.findall(r'class="headliner">(.*?)</div>', item, re.S)]
                if not headliners:
                    continue  # nights given only as a poster (karaoke, dance parties)
                support = [clean_text(b) for b in re.findall(r"<span>([^<,]+)</span>", item.split('class="bands"')[-1]) if b.strip()] if 'class="bands"' in item else []
                link = re.search(r'<a href="([^"]+)"', item)
                tickets = re.search(r'href="([^"]+)" class="fl-button"', item)
                image = re.search(r"background-image: url\(([^)]+)\)", item)
                events.append({
                    "venue": source["venue"],
                    "title": " / ".join(headliners),
                    "artists": headliners + support,
                    "start": first.replace(day=int(day.group(1))),
                    "url": link.group(1) if link else source["url"],
                    "ticket_url": tickets.group(1).replace("%20", "").strip() if tickets else None,
                    "image": image.group(1) if image else None,
                })
    return events


def artsopolis(source, fetch, today):
    """Arts calendars built on Artsopolis (Sacramento365). A category page lists each event's
    title, venue and dates ("Nov 13 - Dec 15", or one date); a run of days is an exhibition.
    The site asks for five seconds between requests. `places` {pattern: [id, info]} keeps only the
    venues that match, under those ids; `more_urls` adds other category pages, as [url, category]."""
    events = []
    for more_url, category in source.get("more_urls", []):
        events += [dict(e, category=category) for e in
                   artsopolis(dict(source, url=more_url, more_urls=[]), fetch, today)]
        time.sleep(5)
    url = source["url"]
    for page in range(source.get("pages", 3)):
        text = fetch(url)
        for card in text.split('<div class="card-inner">')[1:]:
            link = re.search(r'href="(https://[^"]+/event/[^"]+)"', card)
            title = re.search(r'class="ev-tt"[^>]*>(.*?)</span>', card, re.S)
            venue = re.search(r"class='venue-event[^']*'>.*?<a[^>]*>(.*?)</a>", card, re.S)
            span = re.search(r'class="md">(.*?)</div>', card, re.S)
            nxt = re.search(r'class="item">([^<]+)<', card)
            if not (link and title and venue and (span or nxt)):
                continue
            place = clean_text(html.unescape(venue.group(1)))
            name = place.rsplit(",", 1)[0].strip() if "," in place else place
            known = None
            if source.get("places"):
                known = next((v for pattern, v in source["places"].items() if re.search(pattern, name, re.I)), None)
                if not known:
                    continue
            base = {
                "venue": known[0] if known else (source.get("venue_map") or {}).get(slugify(name), slugify(name)),
                "venue_info": known[1] if known else {"name": name, "address": place},
                "title": clean_text(html.unescape(re.sub(r"<[^>]+>", "", title.group(1)))),
                "url": link.group(1),
                "ticket_url": link.group(1),
            }
            dates = clean_text(html.unescape(span.group(1))).replace("\xa0", " ") if span else ""
            if " - " in dates:
                first, last = [parse_day_text(d.strip(), today) for d in dates.split(" - ", 1)]
                if first and last and first > last:
                    first = date(first.year - 1, first.month, first.day)
                if last and last >= today and not any(e["url"] == base["url"] for e in events):
                    events.append(dict(base, start=datetime.combine(first or today, datetime.min.time()),
                                       end=last, exhibition=True))
                continue
            when = re.match(r"([A-Z][a-z]{2} \d{1,2}, \d{4})(?: at (\d{1,2}:\d{2}\s*[ap]m))?", clean_text(nxt.group(1))) if nxt else None
            if when:
                day = datetime.strptime(when.group(1), "%b %d, %Y")
                clock = parse_clock(when.group(2)) if when.group(2) else None
                start = combine(day.date(), clock) if clock else day
                if not any(e["url"] == base["url"] and e["start"] == start for e in events):
                    events.append(dict(base, start=start))
        more = re.search(r'href="([^"]+/page/%d/)"' % (page + 2), text)
        if not more:
            break
        url = more.group(1)
        time.sleep(5)
    return events


def ical_time(key, value):
    """One iCalendar date or date-time, with its TZID if it has one. A plain date comes back as
    midnight, which the app shows as "Time TBA"."""
    value = value.strip()
    if value.endswith("Z"):
        return datetime.strptime(value[:15], "%Y%m%dT%H%M%S").replace(tzinfo=timezone.utc)
    if "T" in value:
        moment = datetime.strptime(value[:15], "%Y%m%dT%H%M%S")
        zone = re.search(r"TZID=([^;:]+)", key)
        if zone:
            try:
                moment = moment.replace(tzinfo=ZoneInfo(zone.group(1)))
            except Exception:
                pass
        return moment
    return datetime.strptime(value[:8], "%Y%m%d")


def ical_repeats(start, rule, skipped, first, last):
    """The dates from first to last on which a repeating entry (its RRULE) falls, for the daily,
    weekly, monthly and yearly rules venue calendars use: "every Wednesday", "the third Thursday",
    "the 5th of each month". skipped holds the dates its EXDATE lines take out."""
    parts = dict(p.split("=", 1) for p in rule.split(";") if "=" in p)
    freq = parts.get("FREQ")
    interval = int(parts.get("INTERVAL") or 1)
    count = int(parts["COUNT"]) if parts.get("COUNT") else None
    until = ical_time("", parts["UNTIL"]).date() if parts.get("UNTIL") else None
    days = []
    for item in filter(None, (parts.get("BYDAY") or "").split(",")):
        match = re.fullmatch(r"([+-]?\d*)([A-Z]{2})", item)
        if match and match.group(2) in ICAL_DAYS:
            days.append((int(match.group(1)) if match.group(1) not in ("", "+", "-") else 0, ICAL_DAYS[match.group(2)]))
    month_days = [int(d) for d in (parts.get("BYMONTHDAY") or "").split(",") if d.lstrip("-").isdigit()]
    origin = start.date()
    week_origin = origin - timedelta(days=origin.weekday())

    def falls(day):
        if freq == "DAILY":
            return (day - origin).days % interval == 0
        if freq == "WEEKLY":
            if ((day - timedelta(days=day.weekday())) - week_origin).days // 7 % interval:
                return False
            return day.weekday() in ([d for _, d in days] or [origin.weekday()])
        if freq == "MONTHLY":
            if ((day.year - origin.year) * 12 + day.month - origin.month) % interval:
                return False
            if month_days:
                length = ((day.replace(day=28) + timedelta(days=4)).replace(day=1) - timedelta(days=1)).day
                return any(day.day == (d if d > 0 else length + d + 1) for d in month_days)
            if days:
                length = ((day.replace(day=28) + timedelta(days=4)).replace(day=1) - timedelta(days=1)).day
                for nth, weekday in days:
                    if day.weekday() != weekday:
                        continue
                    if nth == 0 or nth == (day.day - 1) // 7 + 1 or (nth < 0 and -nth == (length - day.day) // 7 + 1):
                        return True
                return False
            return day.day == origin.day
        if freq == "YEARLY":
            return (day.year - origin.year) % interval == 0 and (day.month, day.day) == (origin.month, origin.day)
        return False

    found = []
    seen = 0
    day = origin
    stop = min(last, until) if until else last
    while day <= stop:
        if falls(day):
            seen += 1
            if count and seen > count:
                break
            if day >= first and day not in skipped:
                found.append(day)
        day += timedelta(days=1)
    return found


def ical_feed(source, fetch, today):
    """A standard iCalendar (.ics) feed: WordPress's Events Manager at /events.ics (Harvard & Stone),
    a public Google Calendar (Little Longhorn Saloon, NeWorlDeli) or a Timely calendar's subscribe
    link (ARTSmemphis). Repeating entries, such as a Wednesday residency, are spelled
    out date by date for the next four months, leaving out the dates the calendar cancels or moves.
    With "title_times", an all-day entry's time is read from its title ("Kate Howard 7-9" is 7 p.m.)."""
    url = source["url"]
    if source.get("link"):
        # The feed's address carries a code that changes (EventON's "Download all events as ICS
        # file" at LaurelThirst), so read today's link from the calendar page.
        found = re.search(r'href="([^"]*%s[^"]*)"' % source["link"], fetch(url))
        if not found:
            raise ValueError("no calendar download link on %s" % url)
        url = urllib.parse.urljoin(url, html.unescape(found.group(1)))
    text = fetch(url)
    # Long lines are folded onto the next line with a leading space.
    text = re.sub(r"\r?\n[ \t]", "", text)
    blocks = []
    for block in text.split("BEGIN:VEVENT")[1:]:
        block = block.split("END:VEVENT")[0]
        fields, skipped = {}, set()
        for line in block.splitlines():
            key, _, value = line.partition(":")
            name = key.split(";")[0].upper()
            fields.setdefault(name, (key, value.strip()))
            if name == "EXDATE":
                for item in value.split(","):
                    try:
                        skipped.add(ical_time(key, item).date())
                    except ValueError:
                        pass
        if "DTSTART" in fields and "SUMMARY" in fields:
            blocks.append((fields, skipped))
    # An entry with a RECURRENCE-ID replaces (or cancels) one date of a repeating entry.
    moved = {}
    for fields, _ in blocks:
        if "RECURRENCE-ID" in fields and "UID" in fields:
            try:
                moved.setdefault(fields["UID"][1], set()).add(ical_time(*fields["RECURRENCE-ID"]).date())
            except ValueError:
                pass
    events = []
    last = today + timedelta(days=120)
    for fields, skipped in blocks:
        if fields.get("STATUS", ("", ""))[1].upper() == "CANCELLED":
            continue
        try:
            start = ical_time(*fields["DTSTART"])
        except ValueError:
            continue
        title = html.unescape(fields["SUMMARY"][1].replace("\\,", ",").replace("\\;", ";").replace("\\n", " "))
        if source.get("title_times") and "T" not in fields["DTSTART"][1]:
            clock = re.search(r"[\s.,]+(\d{1,2})(?::(\d{2}))?\s*(am|pm)?\s*-\s*\d{1,2}(?::\d{2})?\s*(am|pm)?\s*$", title, re.I)
            if clock:
                hour, minute = int(clock.group(1)), int(clock.group(2) or 0)
                meridian = (clock.group(3) or clock.group(4) or "").lower()
                if meridian == "pm" and hour < 12 or not meridian and hour < 11:
                    hour += 12
                if hour < 24:
                    start = start.replace(hour=hour, minute=minute)
                    title = title[:clock.start()].rstrip(" .,-")
        url = fields.get("URL", ("", ""))[1] or None
        place = ical_place(source, fields)
        if place is None:
            continue
        labels = fields.get("CATEGORIES", ("", ""))[1]
        category = next((c for pattern, c in source.get("categories", []) if re.search(pattern, labels, re.I)), None)
        extra = {"category": category} if category else {}
        rule = fields.get("RRULE", ("", ""))[1]
        until = re.search(r"UNTIL=(\d{8})", rule)
        if category == "museum" and until and re.search(r"FREQ=(DAILY|WEEKLY)", rule):
            # A show on view every day is one exhibition, not a listing per day.
            end = datetime.strptime(until.group(1), "%Y%m%d").date()
            if end >= today:
                events.append(dict(place, title=title, start=start, end=end, exhibition=True,
                                   url=url, ticket_url=url, **extra))
            continue
        if "RRULE" in fields and "RECURRENCE-ID" not in fields:
            skipped = skipped | moved.get(fields.get("UID", ("", ""))[1], set())
            dates = ical_repeats(start, rule, skipped, today, last)
            starts = [start.replace(year=d.year, month=d.month, day=d.day) for d in dates]
        else:
            starts = [start]
        for moment in starts:
            if moment.date() >= today:  # past entries would only add venues with nothing on
                events.append(dict(place, title=title, start=moment, url=url, ticket_url=url, **extra))
    return events


def ical_place(source, fields):
    """Where an entry happens. A one-room feed names its venue; a citywide arts calendar
    (ARTSmemphis) gives each entry's place as "Orpheum Theatre @ 203 S. Main Street, Memphis".
    "venue_map" points names the app already knows at their venue; unnamed places are skipped."""
    if not source.get("by_location"):
        return {"venue": source["venue"]}
    location = fields.get("LOCATION", ("", ""))[1].replace("\\,", ",").replace("\\;", ";")
    name, _, address = location.partition(" @ ")
    name = clean_text(html.unescape(name.split(",")[0] if not address else name))
    if not name or re.search(source.get("skip_places", r"^(tbd|tba|to be determined|online|virtual)\b"), name, re.I):
        return None
    address = clean_text(address.replace(", United States", "")) or None
    info = {"name": name, "address": address}
    for pattern, venue in (source.get("venue_map") or {}).items():
        if re.search(pattern, name, re.I):
            return {"venue": venue, "venue_info": info}
    return {"venue": slugify(name), "venue_info": info}


def timely_pages(source, fetch, today):
    """Timely calendars (Continental Club, C-Boy's) read from their public pages on events.timely.fun.
    Timely's own data API (timelyapp.time.ly) asks crawlers to stay away, so the calendar's sitemap
    gives each date's event page (".../event/<id>/<local date and time>"), and each page carries
    JSON-LD with the show's name, UTC start and room. `days` limits how far ahead to read (each date
    is its own page); `rooms` maps a room name to its venue id, or [id, venue info], and drops
    rooms it doesn't name (the Continental Club's calendar also holds its upstairs Gallery)."""
    base = "https://events.timely.fun/%s" % source["slug"]
    last = (today + timedelta(days=source.get("days", 45))).strftime("%Y%m%d")
    first = today.strftime("%Y%m%d")
    pages = sorted(set((day, url) for url, day in re.findall(
        r"<loc>(%s/event/\d+/(\d{8})\d*)</loc>" % re.escape(base), fetch(base + "/sitemap.xml"))
        if first <= day <= last))[:source.get("limit", 200)]
    events = []
    for number, (_, url) in enumerate(pages):
        if number:
            time.sleep(source.get("delay", 0.5))
        try:
            items = list(json_ld_events(fetch(url)))
        except Exception:
            continue
        for item in items[:1]:
            start = parse_iso(item.get("startDate"))
            if not start or "Cancel" in str(item.get("eventStatus")):
                continue
            place = item.get("location") if isinstance(item.get("location"), dict) else {}
            room = clean_text(html.unescape(str(place.get("name") or "")))
            venue, info = source["venue"], None
            if source.get("rooms"):
                match = next((v for pattern, v in source["rooms"].items() if re.search(pattern, room, re.I)), None)
                if not match:
                    continue
                venue, info = match if isinstance(match, list) else (match, None)
            event = {
                "venue": venue,
                "title": clean_text(html.unescape(item.get("name") or "")),
                "start": start,
                "url": url,
                "image": image_url(item.get("image")),
            }
            if info:
                event["venue_info"] = info
            events.append(event)
    return events


def thundertix(source, fetch, today):
    """Venues selling through ThunderTix (the Baked Potato, Ground Floor Theatre). The public event
    list gives each show's name and date; where it leaves the time to the show's own page, that's TBA
    unless "follow" is set. A box office with one show on sale redirects straight to that show's
    page, whose performance list gives every night with its time."""
    page = fetch(source["url"])
    if "performance-list-date" in page and "event_box" not in page:
        return thundertix_performances(source, page, source["url"])
    events = []
    for box in page.split("event_box")[1:]:
        title = re.search(r"<h1>(.*?)</h1>", box, re.S)
        when = re.search(r'class="event_date">\s*\w+,?\s+(\w+\s+\d{1,2},\s+\d{4})(?:\s*-\s*(\d{1,2}:\d{2} [AP]M))?', box)
        link = re.search(r'href="(/events/\d+)"', box)
        if not (title and when):
            continue
        image = re.search(r'<img src="([^"]+)"', box)
        url = urllib.parse.urljoin(source["url"], link.group(1)) if link else source["url"]
        if source.get("follow") and link:
            time.sleep(1)
            shows = thundertix_performances(source, fetch(url), url)
            if shows:
                events.extend(shows)
                continue
        events.append({
            "venue": source["venue"],
            "title": clean_text(title.group(1)),
            "start": combine(datetime.strptime(re.sub(r"\s+", " ", when.group(1)), "%B %d, %Y").date(),
                             parse_clock(when.group(2)) if when.group(2) else None),
            "url": url,
            "ticket_url": url,
            "image": image.group(1) if image else None,
            "sold_out": "sold out" in box.lower(),
        })
    return events


def thundertix_performances(source, page, url):
    """The performance rows on a ThunderTix show page: each has a local datetime and, when
    it's gone, a sold-out badge."""
    title = re.search(r'<meta property="og:title" content="([^"]+)"', page)
    title = clean_text(html.unescape(re.sub(r"\s+via ThunderTix$", "", title.group(1)))) if title else ""
    image = re.search(r'<meta property="og:image" content="([^"]+)"', page)
    events = []
    for row in page.split('class="event-wrapper performance-list-row')[1:]:
        when = re.search(r'performance-list-date" datetime="([^"]+)"', row)
        if not (title and when):
            continue
        events.append({
            "venue": source["venue"],
            "title": title,
            "start": datetime.fromisoformat(when.group(1)[:19]),  # local wall time
            "url": url.split("?")[0],
            "ticket_url": url.split("?")[0],
            "image": image.group(1) if image else None,
            "sold_out": "sold_out" in row or "sold out" in row.lower(),
        })
    return events


def universe_host(source, fetch, today):
    """A host's listings on Universe (Ticketmaster's self-serve ticketing; Hyde Park Theatre). The public
    listings API the event pages read gives every performance with its local time. "user" is the
    host id that any of the host's listings carries (/api/v2/listings/<code> → host_id)."""
    events, offset, total = [], 0, 1
    while offset < min(total, 500):
        if offset:
            time.sleep(1)
        data = json.loads(fetch("https://www.universe.com/api/v2/users/%s/listings?limit=50&offset=%d"
                                % (source["user"], offset)))
        total = (data.get("meta") or {}).get("count") or 0
        offset += 50
        listings = {item["id"]: item for item in data.get("listings") or []}
        for item in data.get("events") or []:
            listing = listings.get(item.get("listing_id")) or {}
            start = datetime.fromisoformat(item["start_time"][:19])  # local wall time
            if start.date() < today or listing.get("privacy") != "public" or item.get("state") != "normal":
                continue
            url = "https://www.universe.com/events/%s" % (listing.get("slug_param") or listing.get("slug"))
            events.append({
                "venue": source["venue"],
                "title": clean_text(html.unescape(listing.get("title") or "")),
                "start": start,
                "url": url,
                "ticket_url": url,
                "sold_out": bool(item.get("full")),
            })
        if not data.get("events"):
            break
    return events


def juicebox_programs(source, fetch, today):
    """WordPress sites built by Juicebox (the Blanton): the calendar block reads /wp-json/wp/v2/programs
    with response_type=juicebox-events, which adds each program's local start time."""
    base = source["url"].rstrip("/")
    events = []
    for page in range(1, 6):
        query = urllib.parse.urlencode({"response_type": "juicebox-events", "featured_only": "true", "per_page": 50,
                                        "page": page, "start_date": int(datetime.combine(today, datetime.min.time()).timestamp())})
        try:
            items = json.loads(fetch(base + "/wp-json/wp/v2/programs?" + query))
        except urllib.error.HTTPError as error:
            if error.code == 400:  # past the last page
                break
            raise
        for item in items:
            when = ((item.get("start_date") or {}).get("date") or {}).get("mysql")
            if not when or item.get("all_day"):
                continue
            start = datetime.strptime(when, "%Y-%m-%d %H:%M:%S")
            if start.date() < today:
                continue
            events.append({
                "venue": source["venue"],
                "title": clean_text(html.unescape((item.get("title") or {}).get("rendered") or "")),
                "start": start,
                "url": item.get("url") or item.get("link"),
                "ticket_url": item.get("url") or item.get("link"),
            })
        if len(items) < 50:
            break
    return events


def bullock_calendar(source, fetch, today):
    """The Bullock Museum's calendar (thestoryoftexas.com/calendar/?_post_type_filter=event): one
    list item per program, with a label, the title link and each showtime as a datetime. The
    featured strip repeats some items; IMAX and theater screenings are films."""
    events, seen = [], set()
    for item in fetch(source["url"]).split('<li class="Listing-item ')[1:]:
        link = re.search(r'Listing-title-link[^"]*" href="([^"]+)">(.*?)</a>', item, re.S)
        if not link:
            continue
        label = " ".join(re.findall(r'Listing-labels-text[^>]*>\s*(.*?)\s*<', item, re.S))
        image = re.search(r'Listing-thumbnail-image"[^>]*src="([^"]+)"', item)
        for when in sorted(set(re.findall(r'Listing-times-item" datetime="([^"]+)"', item))):
            start = datetime.fromisoformat(when[:19])
            if start.date() < today or (link.group(1), start) in seen:
                continue
            seen.add((link.group(1), start))
            event = {
                "venue": source["venue"],
                "title": clean_text(html.unescape(re.sub(r"<[^>]+>", "", link.group(2)))),
                "start": start,
                "url": link.group(1),
                "ticket_url": link.group(1),
                "image": image.group(1) if image else None,
            }
            if re.search(r"imax|theat", label, re.I):
                event["category"] = "film"
            events.append(event)
    return events


VENUEPILOT_QUERY = """{ paginatedEvents(arguments: {accountIds: [%s], startDate: "%s", page: %d, limit: 100}) {
  collection { id name date doorTime startTime status ticketsUrl minimumAge images support
               announceArtists { name } venue { name street1 city state } }
  metadata { totalCount } } }"""


def venuepilot(source, fetch, today):
    """VenuePilot, the ticketing behind many independent rooms (Ivy Room and others).
    Its public events API is what each venue's own calendar widget reads."""
    from scrape import USER_AGENT
    events = []
    for page in range(1, 6):
        body = json.dumps({"query": VENUEPILOT_QUERY % (",".join(str(a) for a in source["accounts"]), today.isoformat(), page)}).encode()
        request = urllib.request.Request("https://www.venuepilot.co/graphql", data=body,
                                         headers={"Content-Type": "application/json", "User-Agent": USER_AGENT})
        with urllib.request.urlopen(request, timeout=30) as response:
            data = json.loads(response.read())["data"]["paginatedEvents"]
        for item in data["collection"]:
            status = (item.get("status") or "").lower()
            name = clean_text(item.get("name") or "")
            if not name or "private" in status or "private" in name.lower() or "closed" in name.lower():
                continue
            day = date.fromisoformat(item["date"])
            if day < today:
                continue

            def at(value):
                # VenuePilot gives "20:00:00"; midnight means no time was set.
                if not value or value == "00:00:00":
                    return datetime(day.year, day.month, day.day)
                hour, minute = int(value[:2]), int(value[3:5])
                return datetime(day.year, day.month, day.day, hour, minute)
            place = item.get("venue") or {}
            artists = [a["name"] for a in item.get("announceArtists") or [] if a.get("name")]
            events.append({
                "venue": source.get("venue") or slugify(place.get("name") or ""),
                "venue_info": {"name": place.get("name"), "address": ", ".join(filter(None, [place.get("street1"), place.get("city"), place.get("state")])), "city": place.get("city")},
                "title": name,
                "artists": artists,
                "start": at(item.get("startTime")),
                "doors": at(item.get("doorTime")) if item.get("doorTime") not in (None, "00:00:00") else None,
                "url": item.get("ticketsUrl") or source.get("site"),
                "ticket_url": item.get("ticketsUrl"),
                "image": (item.get("images") or [None])[0],
                "age": item.get("minimumAge"),
                "sold_out": "sold out" in status,
                "cancelled": "cancel" in status,
            })
        if page * 100 >= (data.get("metadata") or {}).get("totalCount", 0):
            break
        time.sleep(1)
    return events


def tnew(source, fetch, today):
    """Tessitura's TNEW ticketing (tickets.<theater>.org), used by many theaters and arts
    centers. The /events page loads its list from this endpoint, which robots.txt allows."""
    from scrape import USER_AGENT
    base = source["url"].rstrip("/")
    body = json.dumps({
        "startDate": today.isoformat() + "T00:00:00",
        "endDate": (today + timedelta(days=source.get("days", 365))).isoformat() + "T00:00:00",
        "keywordIds": None, "productionSeasonIdFilter": [],
    }).encode()
    request = urllib.request.Request(base + "/api/products/productionseasons", data=body,
                                     headers={"Content-Type": "application/json", "User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=30) as response:
        productions = json.loads(response.read())
    if isinstance(productions, dict):  # newer TNEW versions (ZACH) wrap the list
        productions = productions.get("productions") or []
    categories = source.get("product_types", {})
    events = []
    for production in productions:
        if not production.get("isVisible", True):
            continue
        for performance in production.get("performances") or []:
            if not performance.get("isPerformanceVisible", True):
                continue
            if source.get("place") and not re.search(source["place"], performance.get("productTypeName") or ""):
                continue  # the BSO names each performance's hall in its product type
            status = (performance.get("performanceStatusMessage") or "").lower()
            event = {
                "venue": source["venue"],
                "title": clean_text((production.get("productionTitle") if source.get("production_titles") else None)
                                    or performance.get("performanceTitle") or production.get("productionTitle") or ""),
                "start": datetime.fromisoformat(performance["performanceDate"]),
                "url": performance.get("actionUrl") or production.get("productionSeasonActionUrl"),
                "ticket_url": performance.get("actionUrl"),
                "image": production.get("listingImageUrl"),
                "sold_out": "sold out" in status,
                "cancelled": "cancel" in status,
            }
            category = categories.get(str(performance.get("productTypeId")))
            if category:
                event["category"] = category
            events.append(event)
    return events


def bandzoogle(source, fetch, today):
    """Bandzoogle sites' calendar pages (the Elephant Room and many small rooms and artists)."""
    events = []
    for block in fetch(source["url"]).split('<div class="event-detail"')[1:]:
        title = re.search(r'event-title[^>]*>\s*<a href="([^"]+)">(.*?)</a>', block, re.S)
        when = re.search(r'class="date-long">.*?<span class="date">([^<]+)</span>(?:\s*@\s*<span class="time">([^<]+)</span>)?', block, re.S)
        if not (title and when):
            continue
        day = parse_month_day(re.sub(r"^\w+,\s*", "", when.group(1)), today)
        image = re.search(r'<img[^>]+src="([^"]+)"', block)
        events.append({
            "venue": source["venue"],
            "title": clean_text(html.unescape(re.sub(r"<[^>]+>", "", title.group(2)))),
            "start": combine(day, parse_clock(when.group(2)) if when.group(2) else None),
            "url": title.group(1),
            "ticket_url": title.group(1),
            "image": ("https:" + image.group(1)) if image and image.group(1).startswith("//") else (image.group(1) if image else None),
        })
    return events


def creek_calendar(source, fetch, today):
    """The Creek and The Cave's /calendar page: one dialog per day listing each show and
    its set times ("7:00 PM & 9:00 PM")."""
    page = fetch(source["url"])
    base = re.match(r"https?://[^/]+", source["url"]).group(0)
    events, seen = [], set()
    for day_id, body in re.findall(r'<dialog id="show-calendar-day-(\d{4}-\d{2}-\d{2})"(.*?)</dialog>', page, re.S):
        day = date.fromisoformat(day_id)
        for href, title, times in re.findall(r'<a href="([^"]+)"[^>]*>\s*<span[^>]*>\s*<h4[^>]*>(.*?)</h4>\s*<p[^>]*>(.*?)</p>', body, re.S):
            url = base + href.split("?")[0]
            name = clean_text(html.unescape(title))
            for clock in re.findall(r"\d{1,2}:\d{2}\s*[AP]M", html.unescape(times)) or [None]:
                key = (day, name, clock)
                if key in seen:
                    continue
                seen.add(key)
                events.append({
                    "venue": source["venue"],
                    "title": name,
                    "start": combine(day, parse_clock(clock) if clock else None),
                    "url": url,
                    "ticket_url": url,
                })
    return events


def ticketsauce(source, fetch, today):
    """Ticketsauce organizer pages (<org>.ticketsauce.com), such as Vulcan Gas Company."""
    page = fetch(source["url"])
    base = re.match(r"https?://[^/]+", source["url"]).group(0)
    events = []
    for card in page.split('<div class="event-card ')[1:]:
        text = [t.strip() for t in re.split(r"<[^>]+>", card) if t.strip() and t.strip() not in ("More details", "Tickets")]
        when = next((t for t in text if re.search(r"\w+, \w{3} \d{1,2}, \d{4}", t)), None)
        link = re.search(r'href="((?:https?://[^"]+)?/e/[^"/]+)"', card)
        if not (when and link):
            continue
        i = text.index(when)
        title = text[i - 1] if i else None
        m = re.search(r"(\w{3} \d{1,2}, \d{4})(?: from (\d{1,2}:\d{2} [AP]M))?", when)
        if not (title and m):
            continue
        day = datetime.strptime(m.group(1), "%b %d, %Y").date()
        url = link.group(1) if link.group(1).startswith("http") else base + link.group(1)
        image = re.search(r'<img src="([^"]+)"', card)
        events.append({
            "venue": source["venue"],
            "title": clean_text(html.unescape(title)),
            "start": combine(day, parse_clock(m.group(2)) if m.group(2) else None),
            "url": url,
            "ticket_url": url,
            "image": image.group(1) if image else None,
        })
    return events


def ticketweb_widget(source, fetch, today):
    """TicketWeb's newer WordPress event widget ("tw-widget-event"), as on The Coach House."""
    events = []
    # Both widget layouts give each event an image box, then its name, date and links.
    for block in re.split(r'<div class="tw-event-image', fetch(source["url"]))[1:]:
        name = re.search(r'tw-event-name[^>]*>\s*<a href="([^"]+)"[^>]*>(.*?)</a>', block, re.S)
        stamp = re.search(r'tw-event-date-time[^>]*>(.*?)(?:tw-event-price|tw-event-links|</li>)', block, re.S)
        text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", stamp.group(1))) if stamp else ""
        date_part = re.search(r"([A-Z][a-z]{2}) (\d{1,2})(?:st|nd|rd|th)?", text)
        clock = re.search(r"(?:Show|@)\s*(\d{1,2}:\d{2}\s*[ap]m)", text) or re.search(r"(\d{1,2}:\d{2}\s*[ap]m)", text)
        if not (name and date_part):
            continue
        day = parse_month_day("%s %s" % date_part.groups(), today)
        artists = [clean_text(html.unescape(a)) for a in re.findall(r'class="tw-billing-\d+">\s*([^<]+?)\s*</a>', block)]
        tickets = re.search(r'tw-event-ticketing-link.*?href="([^"]+)"', block, re.S)
        image = re.search(r'<img src="([^"]+)"', block)
        prefix = re.search(r'tw-event-prefix-text[^>]*>(.*?)</div>', block, re.S)
        events.append({
            "venue": source["venue"],
            "title": clean_text(html.unescape(re.sub(r"<[^>]+>", "", name.group(2)))),
            "tour": clean_text(re.sub(r"<[^>]+>", "", prefix.group(1))) if prefix and prefix.group(1).strip() else None,
            "start": combine(day, parse_clock(clock.group(1)) if clock else None),
            "artists": artists or None,
            "url": name.group(1).split("#")[0],
            "ticket_url": tickets.group(1) if tickets else None,
            "image": image.group(1) if image else None,
            "sold_out": "sold out" in block.lower(),
        })
    return events


def fever(source, fetch, today):
    """Fever (feverup.com) city category pages, such as Candlelight concerts in Orange County.
    Each concert ("plan") page gives its next date and venue in JSON-LD; venues are created
    from the plans themselves. robots.txt allows these pages."""
    page = fetch(source["url"])
    plans = ["/m/" + n for n in dict.fromkeys(re.findall(r'feverup\.com/(?:[a-z]{2}/)?m/(\d+)|href="/m/(\d+)"', page) and
             [a or b for a, b in re.findall(r'feverup\.com/(?:[a-z]{2}/)?m/(\d+)|href="/m/(\d+)"', page)])][: source.get("max_plans", 40)]
    events = []
    for path in plans:
        time.sleep(1.5)
        try:
            plan = fetch("https://feverup.com" + path)
        except Exception:
            continue
        found = None
        for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', plan, re.S):
            try:
                data = json.loads(block)
            except ValueError:
                continue
            for item in data if isinstance(data, list) else [data]:
                if item.get("@type") == "Event" and item.get("startDate"):
                    found = item
        if not found:
            continue
        place = found.get("location") or {}
        venue_name = clean_text(place.get("name") or "")
        if not venue_name or "secret" in venue_name.lower():
            continue
        street = re.search(r'"address"\s*:\s*"([^"]{5,120})"', plan)
        address = street.group(1) if street else None
        if address and "secret" in address.lower():
            continue
        city = re.search(r",\s*([A-Za-z .]+),\s*(?:CA,?\s*)?\d{5}", address or "")
        if source.get("cities") and city and city.group(1).strip() not in source["cities"]:
            continue
        events.append({
            "venue": slugify(venue_name),
            "venue_info": {"name": venue_name, "address": address, "city": city.group(1).strip() if city else None},
            "title": clean_text(html.unescape(found["name"])),
            "start": datetime.fromisoformat(found["startDate"]),
            "url": found.get("url") or "https://feverup.com" + path,
            "ticket_url": found.get("url") or "https://feverup.com" + path,
            "image": found.get("image") if isinstance(found.get("image"), str) else None,
            "sold_out": "SoldOut" in str((found.get("offers") or [{}])[0].get("availability", "")),
        })
    return events


FEVER_CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "fever-cache.json")
FEVER_CATEGORIES = {  # Fever's category pages, in the order a show is claimed by one.
    "stand-up": "comedy", "the-jazz-room": "music", "candlelight": "music", "music-events": "music",
    "theater-play": "theater", "dance-performance": "theater", "theater-comedy-shows": "theater",
}
FEVER_COMEDY = re.compile(r"\b(comedy|comedian|stand[- ]?up|improv|roast|crowd work|open mic|laugh)", re.I)
# Shows on a Fever front page, among its walking tours, museums and gift cards.
FEVER_SHOWS = re.compile(r"\b(ballet|dance show|musical|theat(?:er|re) of|cabaret|burlesque|cirque|drag|jury experience|neon moves"
                         r"|magic\w*( \w+)? show|rock-a-hula|night of poe|speakeasy|afterdark)\b", re.I)


def fever_plan(page):
    """A Fever show ("plan") page: its name, picture, venue and every listed performance.
    Pages with an Event in JSON-LD give one date; the page's embedded app state lists all of
    them (time-of-day entries under each day), plus the venue's address and coordinates."""
    plan = {"sessions": []}
    for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', page, re.S):
        try:
            data = json.loads(block)
        except ValueError:
            continue
        for item in data if isinstance(data, list) else [data]:
            if item.get("@type") in ("Event", "Product"):
                plan["name"] = plan.get("name") or clean_text(html.unescape(item.get("name") or ""))
                image = item.get("image")
                image = image.get("url") if isinstance(image, dict) else image
                plan["image"] = plan.get("image") or (image if isinstance(image, str) else None)
            if item.get("@type") == "Event" and item.get("startDate"):
                plan["sessions"].append(item["startDate"])
                place = item.get("location") or {}
                plan.setdefault("venue", clean_text(place.get("name") or ""))
    state = re.search(r'<script id="serverapp-state" type="application/json">(.*?)</script>', page, re.S)
    if state:
        text = state.group(1)
        at = text.find('"places":[')
        if at >= 0:
            try:
                places, _ = json.JSONDecoder().raw_decode(text, at + len('"places":'))
                place = places[0] if places else {}
                plan["venue"] = clean_text(place.get("name") or "") or plan.get("venue")
                plan["address"] = place.get("address")
                plan["lat"] = place.get("latitude")
                plan["lon"] = place.get("longitude")
            except (ValueError, IndexError, AttributeError):
                pass
        times = re.findall(r'"default_label":"\d{1,2}:\d\d\s?[ap]m","value":\{"from":"([^"]+)"', text)
        plan["sessions"] = sorted(set(plan["sessions"]) | set(times))
        if not plan["sessions"]:
            first = re.search(r'"firstActiveSessionDate":"([^"]+)"', text)
            if first:
                plan["sessions"] = [first.group(1)]
    return plan


def fever_city(source, fetch, today):
    """Fever (feverup.com) for one city: music, comedy, theater and dance from its category
    pages (Candlelight, the Jazz Room, stand-up, plays and more). Show pages are kept in
    data/fever-cache.json and read again after three days, so a daily run reads only new or
    stale shows. robots.txt allows these pages."""
    city = source["city"]
    claimed, concerts, front_page = {}, set(), []
    for slug, category in FEVER_CATEGORIES.items():
        try:
            page = fetch(f"https://feverup.com/en/{city}/{slug}")
        except Exception:
            continue
        plans = re.findall(r'data-plan-id="(\d+)"', page)
        # A city without a stand-up or theater page answers with its front page, which lists everything.
        if re.search(r"<title>(?:[^<]*Things to do in|Events in [^<]*Things to do\b)", page):
            front_page.extend(plans)
            time.sleep(0.5)
            continue
        for plan_id in plans:
            claimed.setdefault(plan_id, category)
            if slug in ("candlelight", "the-jazz-room"):
                concerts.add(plan_id)
        time.sleep(0.5)
    for plan_id in front_page:
        claimed.setdefault(plan_id, None)
    if not claimed:
        raise ValueError("no Fever category pages")
    try:
        cache = json.load(open(FEVER_CACHE))
    except (OSError, ValueError):
        cache = {}
    now = time.time()
    reads = 0
    events = []
    # Concerts first: a small city's other pages are mostly gift cards, which used up the reads.
    ordered = sorted(claimed.items(), key=lambda plan: plan[0] not in concerts)
    for plan_id, category in ordered[: source.get("max_plans", 80)]:
        entry = cache.get(plan_id)
        if (not entry or now - entry.get("read", 0) > 3 * 86400) and reads < source.get("max_reads", 30):
            time.sleep(1.2)
            reads += 1
            try:
                entry = dict(fever_plan(fetch(f"https://feverup.com/m/{plan_id}")), read=now)
                cache[plan_id] = entry
            except Exception:
                pass
        if not entry:
            continue
        entry["seen"] = now
        venue = entry.get("venue") or ""
        if not venue or "secret" in venue.lower() or "secret" in (entry.get("address") or "").lower():
            continue
        # City names Fever shares between places (Birmingham, Charleston, Columbia): keep only this one's venues.
        if source.get("center") and not within(entry, source["center"], source.get("radius", 50)):
            continue
        if category is None and not (FEVER_SHOWS.search(entry.get("name") or "") or FEVER_COMEDY.search(entry.get("name") or "")):
            continue
        kind = "music" if (entry.get("name") or "").startswith("Candlelight") else category or "theater"
        if kind == "theater" and FEVER_COMEDY.search(entry.get("name") or ""):
            kind = "comedy"
        horizon = today + timedelta(days=source.get("days", 90))
        starts = [s for s in entry["sessions"] if today.isoformat() <= s[:10] <= horizon.isoformat()]
        for start in starts[: source.get("max_sessions", 40)]:
            try:
                when = datetime.fromisoformat(start)
            except ValueError:
                continue
            events.append({
                "venue": slugify(venue),
                "venue_info": {"name": venue, "address": entry.get("address"), "lat": entry.get("lat"), "lon": entry.get("lon")},
                "title": entry.get("name") or "",
                "start": when,
                "category": kind,
                "url": f"https://feverup.com/m/{plan_id}",
                "ticket_url": f"https://feverup.com/m/{plan_id}",
                "image": entry.get("image"),
            })
    # Forget shows no city has listed for a month.
    cache = {k: v for k, v in cache.items() if now - v.get("seen", v.get("read", 0)) < 30 * 86400}
    with open(FEVER_CACHE, "w") as f:
        json.dump(cache, f, separators=(",", ":"))
    return events

def event_booking(source, fetch, today):
    """Joomla's Event Booking plugin ("eb-event-container" listings), as on the Bowers Museum.
    Follows ?start= pages; `categories` maps the plugin's category ids to Scenester's, and
    events in other categories are skipped when a map is given."""
    base = re.match(r"https?://[^/]+", source["url"]).group(0)
    categories = source.get("categories")
    events, url, pages = [], source["url"], 0
    while url and pages < source.get("pages", 5):
        page = fetch(url)
        pages += 1
        for block in page.split("eb-event-container")[1:]:
            category_id = re.search(r'eb-category-(\d+)', page[max(0, page.find(block) - 120):page.find(block)] + block[:0])
            title = re.search(r'class="eb-event-title" href="([^"]+)">(.*?)</a>', block, re.S)
            when = re.search(r'fa-calendar"></i>\s*(\d{2})\.(\d{2})\.(\d{4})\s*(?:<span class="eb-time">([^<]+)</span>)?', block)
            if not (title and when):
                continue
            category = None
            if categories is not None:
                category = categories.get(category_id.group(1)) if category_id else None
                if not category:
                    continue
            month, day, year = (int(x) for x in when.group(1, 2, 3))
            image = re.search(r'<img src="([^"]+)"', block)
            event = {
                "venue": source["venue"],
                "title": clean_text(html.unescape(title.group(2))),
                "start": combine(date(year, month, day), parse_clock(when.group(4)) if when.group(4) else None),
                "url": base + title.group(1) if title.group(1).startswith("/") else title.group(1),
                "image": (base + urllib.parse.quote(image.group(1))) if image and image.group(1).startswith("/") else (image.group(1) if image else None),
            }
            event["ticket_url"] = event["url"]
            if category:
                event["category"] = category
            events.append(event)
        nxt = re.search(r'href="([^"]*[?&](?:start|limitstart)=(\d+))"', page)
        url = None
        if nxt and int(nxt.group(2)) == pages * 10:
            url = base + html.unescape(nxt.group(1)) if nxt.group(1).startswith("/") else html.unescape(nxt.group(1))
        time.sleep(1)
    return events


def audienceview(source, fetch, today):
    """AudienceView Unlimited event pages (/Online/article/...), as at Irvine Barclay Theatre.
    The page embeds its event list as `searchNames` (field names) and `searchResults` (rows)."""
    page = fetch(source["url"])
    base = re.match(r"https?://[^/]+", source["url"]).group(0)

    def array_after(key):
        start = page.find(key)
        if start < 0:
            return None
        start = page.find("[", start)
        depth = 0
        for i in range(start, len(page)):
            if page[i] == "[":
                depth += 1
            elif page[i] == "]":
                depth -= 1
                if depth == 0:
                    return json.loads(re.sub(r",\s*\]", "]", page[start:i + 1]))
        return None

    names, rows = array_after("searchNames"), array_after("searchResults")
    if not names or rows is None:
        raise ValueError("no AudienceView search results on page")
    events = []
    for row in rows:
        item = dict(zip(names, row))
        stamp = re.match(r"(\d{2})-(\d{2})-(\d{2})$", item.get("data2") or "")
        when = item.get("description") or ""
        if not stamp:
            continue
        day = date(2000 + int(stamp.group(1)), int(stamp.group(2)), int(stamp.group(3)))
        clock = re.search(r"\bat (\d{1,2}(?::\d{2})?\s*[ap]m)", when, re.I)
        image = item.get("image1")
        url = (base + "/Online/default.asp?doWork::WScontent::loadArticle=Load&BOparam::WScontent::loadArticle::article_id="
               + item["id"])
        events.append({
            "venue": source["venue"],
            "title": clean_text(html.unescape(item.get("name") or "")),
            "start": combine(day, parse_clock(clock.group(1).replace(" ", "")) if clock else None),
            "url": url,
            "ticket_url": url,
            "image": (base + image) if image and image.startswith("/") else image or None,
        })
    return events


def event_pages(source, fetch, today):
    """A citywide listing (Louisville Jazz Society) whose own page lists only links; each linked
    event page carries JSON-LD with the date and the bar or club it's at. `link` is the regex for
    event URLs. `local_time` drops a wrong "+00:00" these sites stamp on local times. Each place
    becomes its venue, or the existing one `venue_map` names. Fetches pause a second apiece."""
    page = fetch(source["url"])
    links = list(dict.fromkeys(urllib.parse.urljoin(source["url"], link)  # relative links (Amplify)
                               for link in re.findall(r'href="(%s)"' % source["link"], page)))[:source.get("limit", 60)]
    events = []
    for number, url in enumerate(links):
        if number:
            time.sleep(source.get("delay", 1))
        try:
            detail = fetch(url)
        except Exception:
            continue
        for item in json_ld_events(detail):
            start = parse_iso(item.get("startDate"))
            if not start or start.date() < today:
                continue
            if source.get("local_time"):
                start = start.replace(tzinfo=None)
            place = item.get("location") or {}
            place = place[0] if isinstance(place, list) and place else place
            name = clean_text(html.unescape(str(place.get("name") or ""))) if isinstance(place, dict) else ""
            info = {"name": name, "address": json_ld_address(place)}
            if not name and source.get("venue"):  # one venue's own site, whose JSON-LD leaves the place out (Emmit's Place)
                name, info = source["venue"], None
            elif not name or re.search(source.get("skip_places", r"^(tbd|tba|online|virtual)\b"), "%s %s" % (name, info["address"]), re.I):
                continue
            venue = source.get("venue") or next((v for pattern, v in (source.get("venue_map") or {}).items() if re.search(pattern, name, re.I)), slugify(name))
            events.append({
                "title": clean_text(html.unescape(item.get("name") or "")),
                "start": start,
                "venue": venue,
                "venue_info": info,
                "url": url,
            })
    return events


def heading_cards(source, fetch, today):
    """Show lists where each card's heading (`heading`, default h3) holds the show: a presenter in
    <strong> (dropped), the headliner, and supporting acts in <em> or a following <h4> ("with ...");
    the date and time sit elsewhere in the card ("December 11th, 2026 at 7:30 PM"). Kings Raleigh. `card` splits cards;
    `drop` removes markup whose date isn't the show's (The Vogue's hidden "published" stamp);
    `heading_class` picks the heading by class when another one comes first (Soundwell's day number);
    `rooms` maps a room name printed on the card to its venue id, or [id, venue info] (Beachland's Tavern);
    `clock` is a regex for an hour and minute printed without am or pm (MOTR's "8:30 doors, 9 show");
    `only` keeps cards whose text matches it (The Crofoot also sells other venues' shows);
    `months` with `month_query` (a strftime suffix) also reads the following months' pages."""
    tag = source.get("heading", "h3")
    events, seen = [], set()
    pages = [fetch(source["url"])]
    for ahead in range(1, source.get("months", 1)):
        # First Avenue lists one month per page ("?start_date=20270101").
        month = (today.replace(day=1) + timedelta(days=32 * ahead)).replace(day=1)
        try:
            pages.append(fetch(source["url"] + month.strftime(source["month_query"])))
        except Exception:
            break
    for card in [c for page in pages for c in re.split(source["card"], page)[1:]]:
        if source.get("drop"):
            card = re.sub(source["drop"], " ", card, flags=re.S)
        heading = re.search(r"<%s[^>]*%s[^>]*>(.*?)</%s>" % (tag, source.get("heading_class", ""), tag), card, re.S)
        if not heading:
            continue
        inner = re.sub(r"<strong[^>]*>.*?</strong>", "", heading.group(1), flags=re.S)
        inner = re.sub(r"<em[^>]*>\s*", " ", inner)
        support = re.match(r"\s*<h4[^>]*>\s*(with\b[^<]+)</h4>", card[heading.end():], re.I)
        title = clean_text(html.unescape(re.sub(r"<[^>]+>", " ", inner + (" " + support.group(1) if support else ""))))
        # The date can sit before the heading ("Sunday, March 7th, 2027") or after it.
        rest = clean_text(html.unescape(re.sub(r"<[^>]+>", " ", card[:heading.start()] + " " + card[heading.end():])))
        # Crafthouse prints the date only in the heading ("The Clintones ∙ December 11, 2026").
        day = parse_month_day(rest, today) or parse_month_day(title, today)
        link = re.search(r'href="(https?://[^"]+)"', card)
        if not (title and day) or day < today or (title, day) in seen:
            continue
        if source.get("only") and not re.search(source["only"], rest, re.I):
            continue
        seen.add((title, day))
        room = next((v for pattern, v in (source.get("rooms") or {}).items() if re.search(pattern, rest, re.I)), None)
        venue, info = room if isinstance(room, list) else [room or source["venue"], None]
        clock = parse_clock(rest)
        bare = re.search(source["clock"], card) if source.get("clock") and not clock else None
        if bare:
            # "8:30 doors, 9 show" with no am or pm: an evening show unless "AM" follows.
            hour, minute = int(bare.group(1)), int(bare.group(2) or 0)
            am = re.match(r"\s*a\.?m", card[bare.end():], re.I)
            clock = (hour + 12 if hour < 12 and not am else hour, minute)
        events.append({
            "title": title,
            "start": combine(day, clock),
            "venue": venue,
            "venue_info": info,
            "url": link.group(1) if link else source["url"],
        })
    return events


def passim(source, fetch, today):
    """Club Passim's /live-music/ page: the first week as cards, the rest as an inline
    "remEvents" object keyed by timestamp. `venue_code` keeps the club's own shows (it also
    sells shows at Arrow Street Arts and the Boston Celtic Music Festival)."""
    page = fetch(source["url"])
    events = heading_cards(dict(source, card=r'<li><a href="[^"]*/live-music/events/', heading="h3",
                                drop=r"<em>Doors</em>\s*\d{1,2}(:\d\d)?\s*[AP]M"), lambda url: page, today)
    rest = re.search(r"var remEvents = (\{.*?\});\s", page, re.S)
    for item in (json.loads(rest.group(1)) if rest else {}).values():
        if source.get("venue_code") and item.get("venue") != source["venue_code"]:
            continue
        start = datetime.strptime(item["date_and_time"], "%m/%d/%Y %I:%M %p")
        if start.date() < today:
            continue
        events.append({
            "venue": source["venue"],
            "title": html.unescape(item["title"]),
            "start": start,
            "url": item.get("permalink"),
            "ticket_url": item.get("purchase_url"),
            "image": item.get("image"),
            "sold_out": bool(item.get("sold_out")),
        })
    return events


def freshtix(source, fetch, today):
    """A Freshtix organizer page (The EARL's badearl.freshtix.com): shows grouped under day headings
    ("Thursday December 17th"), each with its title, time and room. `place` keeps rooms matching it."""
    events = []
    for group in fetch(source["url"]).split("<h2")[1:]:
        day = parse_month_day(clean_text(re.sub(r"<[^>]+>", " ", group.split("</h2>", 1)[0].split(">", 1)[-1])), today)
        if not day or day < today:
            continue
        for item in re.split(r"<h3", group)[1:]:
            link = re.search(r'<a[^>]*href="([^"]+)"[^>]*>(.*?)</a>', item, re.S)
            when = re.search(r'ft-event-when">(.*?)</div>', item, re.S)
            where = re.search(r'ft-event-where">(.*?)</div>', item, re.S)
            if not link:
                continue
            if source.get("place") and not (where and re.search(source["place"], clean_text(where.group(1)), re.I)):
                continue
            raw = clean_text(html.unescape(re.sub(r"<[^>]+>", " ", link.group(2))))
            title = re.sub(r"^\*?\s*sold out\s*\*?\s*", "", raw, flags=re.I).strip()
            url = html.unescape(link.group(1)).split("?utm_")[0]
            events.append({
                "venue": source["venue"],
                "title": title,
                "start": combine(day, parse_clock(clean_text(when.group(1))) if when else None),
                "url": url,
                "ticket_url": url,
                "sold_out": title != raw,
            })
    return events


def tix24(source, fetch, today):
    """24Tix, Utah's ticketing site (S&S Presents' Kilby Court, Urban Lounge and Metro, and other
    Salt Lake rooms). Its widget's public feed lists every upcoming show with its room; `room` is the
    regex for the room names that are this source's venue."""
    url = source.get("url", "https://www.24tix.com/upcoming-events.json")
    events, seen = [], set()
    for item in json.loads(fetch(url)).get("events") or []:
        room = clean_text(item.get("venue") or "")
        stamp = re.match(r"\w+ (\w+ \d+ \d{4}), (\d+:\d+ [AP]M)", item.get("date_and_time") or "")
        headliner = clean_text(html.unescape(item.get("headliner") or ""))
        if not (re.search(source["room"], room, re.I) and stamp and headliner):
            continue
        start = datetime.strptime("%s %s" % stamp.groups(), "%b %d %Y %I:%M %p")
        if start.date() < today or (start, headliner) in seen:
            continue
        seen.add((start, headliner))
        support = [clean_text(html.unescape(item.get(k) or "")) for k in ("support", "third_line_support")]
        support = ", ".join(s for s in support if s)
        if len(support) > 90 or re.search(r"[.!?](\s|$)|\b(come|join)\b", support, re.I):
            support = ""  # A blurb in the support line, not band names.
        notice = (item.get("notice") or "").lower()
        events.append({
            "venue": source["venue"],
            "title": headliner + (" with " + support if support else ""),
            "start": start,
            "url": item.get("buy_url") or None,
            "ticket_url": item.get("buy_url") or None,
            "image": item.get("image_url") or None,
            "age": item.get("age_restriction") or None,
            "sold_out": "sold out" in notice,
            "cancelled": "cancel" in notice or "postpone" in notice,
        })
    return events


def month_cells(source, fetch, today):
    """Month-grid calendars where each day cell lists the bands playing and their set times
    (Preservation Hall). `day` splits day cells; `event` splits a cell into bands; `title` is the
    band-name regex. Each band is listed once a night, at its first set. `months` is how many
    months to read: the page itself, then "?month=Jan-2027" and on; `month_url` is a strftime
    suffix for sites that spell later months otherwise (SAK Comedy Lab's "/january-2027")."""
    events, seen = [], set()
    year, month = today.year, today.month
    for number in range(source.get("months", 2)):
        if not number:
            url = source["url"]
        elif source.get("month_url"):
            url = source["url"] + date(year, month, 1).strftime(source["month_url"]).lower()
        else:
            url = "%s?month=%s-%d" % (source["url"], date(year, month, 1).strftime("%b"), year)
        for cell in re.split(source["day"], fetch(url))[1:]:
            parts = re.split(source["event"], cell)
            day = parse_month_day(clean_text(re.sub(r"<[^>]+>", " ", parts[0])), today)
            if not day or day < today:
                continue
            for part in parts[1:]:
                name = re.search(source["title"], part, re.S)
                if not name:
                    continue
                title = clean_text(html.unescape(re.sub(r"<[^>]+>", " ", name.group(1))))
                link = re.search(r'href="(https?://[^"]+)"', part)
                if not title or (title, day) in seen:
                    continue
                seen.add((title, day))
                events.append({
                    "venue": source["venue"],
                    "title": title,
                    "start": combine(day, parse_clock(clean_text(re.sub(r"<[^>]+>", " ", part[name.end():])))),
                    "url": link.group(1) if link else source["url"],
                })
        month = month % 12 + 1
        year += month == 1
    return events


def martyrs_calendar(source, fetch, today):
    """Martyrs' (Chicago): a Drupal calendar view. Each row has "Thu, Dec 17th - Doors 7PM - Show 8PM"
    and the bill as a table of band links, openers first."""
    page = fetch(source["url"])
    events = []
    for row in re.split(r'<div class="views-row ', page)[1:]:
        when = re.search(r'show-schedule-value">\s*<span class="field-content">([^<]+)<', row)
        if not when:
            continue
        day = parse_month_day(when.group(1), today)
        if not day:
            continue
        show = re.search(r"Show\s+(\d{1,2}(?::\d{2})?\s*[AP]M)", when.group(1), re.I)
        bands = re.search(r'show-bands-nid">(.*?)</table>', row, re.S)
        names = [clean_text(html.unescape(re.sub(r"<[^>]+>", "", n))).strip("\xa0 ")
                 for n in re.findall(r"<td>(.*?)</td>", bands.group(1), re.S)] if bands else []
        names = [n for n in reversed(names) if n and not re.search(r"click here|\btip\b|special guest|^w/|on sale|^featuring", n, re.I)]
        if not names:
            continue
        image = re.search(r'<img src="([^"]+)"', row)
        events.append({"venue": source["venue"], "title": " / ".join(names), "artists": names,
                       "start": combine(day, parse_clock(show.group(1)) if show else parse_clock(when.group(1))),
                       "url": source["url"], "ticket_url": source["url"],
                       "image": image.group(1) if image else None,
                       "sold_out": bool(re.search(r"sold\s*out", when.group(1), re.I))})
    return events


def petes_calendar(source, fetch, today):
    """Pete's Candy Store (Brooklyn): a dated list, "December 17th (Thursday)", then one card per act
    with its time."""
    page = fetch(source["url"])
    events = []
    for block in re.split(r'class="CalendarStyles-module__\w+__styledDate">', page)[1:]:
        day = parse_month_day(block[:60], today)
        if not day:
            continue
        for card in re.split(r'class="CalendarStyles-module__\w+__event">', block)[1:]:
            title = re.search(r'styledTitle">(.*?)</h3>', card, re.S)
            if not title:
                continue
            clock = re.search(r'styledContent">\s*(\d{1,2}(?::\d{2})?\s*[ap]m)', card, re.I)
            link = re.search(r'styledLink"[^>]*href="([^"]+)"', card)
            image = re.search(r'<img src="([^"]+)"', card)
            events.append({"venue": source["venue"], "title": clean_text(html.unescape(re.sub(r"<[^>]+>", "", title.group(1)))),
                           "start": combine(day, parse_clock(clock.group(1)) if clock else None),
                           "url": source["url"], "ticket_url": link.group(1) if link and "eventbrite" in link.group(1) else source["url"],
                           "image": image.group(1) if image else None})
    return events


def groundplan_calendar(source, fetch, today):
    """WordPress sites on the Groundplan calendar plugin (54 Below): a month grid of days, each with
    its shows and their performance times. Reads `months` months (default 3) via ?month=December+2026.
    Also reads the plugin's newer markup (Livermore's Bankhead Theater: event__title, action__time);
    `skip_classes` is a regex on an event's classes (its genres) for listings to leave out."""
    events, seen = [], set()
    first = today.replace(day=1)
    for ahead in range(source.get("months", 3)):
        month = (first + timedelta(days=32 * ahead)).replace(day=1)
        page = fetch(source["url"] + "?month=" + month.strftime("%B+%Y"))
        for cell in re.split(r"<div (?:id='[^']*' )?class='date day ", page)[1:]:
            label = re.search(r'day__month">(\w+)</span><span class="day__number">(\d+)', cell)
            if not label:
                continue
            day = parse_month_day("%s %s" % label.groups(), today)
            if not day or day < today:
                continue
            for item in re.split(r'<li class="(?:event )?event-image ', cell)[1:]:
                if source.get("skip_classes") and re.search(source["skip_classes"], item.split('"', 1)[0]):
                    continue
                title = (re.search(r'<a href="([^"]+)"[^>]*>\s*<span class="title">(.*?)</span>', item, re.S)
                         or re.search(r'<a href="([^"]+)"\s*>(?:(?!</a>).)*?<p class="event__title">(.*?)</p>', item, re.S))
                if not title or re.match(r"\s*livestream", title.group(2), re.I):
                    continue
                image = re.search(r'\ssrc="(https://[^"]+)"', item)
                perfs = (re.findall(r'<span class="([^"]*)">(?:<a [^>]*>)?\s*<span class="performance-time">([^<]+)<', item)
                         or re.findall(r'<section class="performance__actions ([^"]*)">\s*<section class="action__time">(?:<a [^>]*>)?\s*([^<]+)<', item))
                for perf in perfs:
                    start = combine(day, parse_clock(perf[1]))
                    key = (title.group(1), start)
                    if key in seen or "cancel" in perf[0]:
                        continue
                    seen.add(key)
                    events.append({"venue": source["venue"], "title": clean_text(html.unescape(title.group(2))),
                                   "start": start, "url": title.group(1), "ticket_url": title.group(1),
                                   "image": image.group(1) if image else None,
                                   "sold_out": "sold" in perf[0]})
    return events


def tickettailor_box_office(source, fetch, today):
    """Ticket Tailor box offices (tickettailor.com/events/<name>), such as Harmonie Hall's: each listing
    gives the title and "Thu Jan 14, 2027 7:15 PM - 10:00 PM"."""
    events = []
    for card in fetch(source["url"]).split('<li class="events-listing__item')[1:]:
        link = re.search(r'<a [^>]*href="([^"]+)" class="event__link">(.*?)</a>', card, re.S)
        when = re.search(r'class="event-meta__date">(.*?)</span>\s*<span class="event-meta__location', card, re.S)
        if not (link and when):
            continue
        text = clean_text(re.sub(r"<[^>]+>", " ", when.group(1)))
        day = re.search(r"(\w{3}) (\d{1,2}) ?, (\d{4})", text)
        if not day:
            continue
        start = datetime.strptime("%s %s %s" % day.groups(), "%b %d %Y")
        clock = parse_clock(text)
        image = re.search(r'<img src="([^"]+)"', card)
        events.append({
            "venue": source["venue"],
            "title": clean_text(html.unescape(link.group(2))),
            "start": combine(start.date(), clock) if clock else start,
            "url": urllib.parse.urljoin("https://www.tickettailor.com", html.unescape(link.group(1))),
            "image": html.unescape(image.group(1)) if image else None,
        })
    return events


def ticketsauce_feed(source, fetch, today):
    """The JSON feed behind a Ticketsauce events widget (Rowdy's sells through Outhouse Tickets,
    a Ticketsauce white label). `url` is the widget's events_by_organization address."""
    data = json.loads(fetch(source["url"])).get("data") or {}
    events = []
    for entry in (data.values() if isinstance(data, dict) else data):
        item = entry.get("Event") or {}
        start = item.get("start") and datetime.strptime(item["start"], "%Y-%m-%d %H:%M:%S")
        if not start or item.get("is_dateless") or item.get("password_protected"):
            continue
        events.append({
            "venue": source["venue"],
            "title": clean_text(html.unescape(item.get("name") or "")),
            "start": start,
            "url": item.get("url"),
            "image": item.get("thumb_url"),
        })
    return events


def rustic_music(source, fetch, today):
    """The Rustic's per-location music pages: cards with a data-event-title, "Friday December 18"
    and "3:00 PM - 5:00 PM"."""
    page = fetch(source["url"])
    events = []
    for card in page.split('data-event-title="')[1:]:
        title = html.unescape(card.split('"', 1)[0])
        link = re.search(r'data-href="([^"]+)"', card)
        day = re.search(r'data-event-rollover-date>([^<]+)<', card)
        clock = re.search(r'data-event-rollover-time>([^<]+)<', card)
        start = parse_month_day(day.group(1), today) if day else None
        if not (title and start):
            continue
        time_of_day = parse_clock(clock.group(1)) if clock else None
        events.append({
            "venue": source["venue"],
            "title": clean_text(title),
            "start": combine(start, time_of_day) if time_of_day else datetime.combine(start, datetime.min.time()),
            "url": urllib.parse.urljoin(source["url"], link.group(1)) if link else None,
        })
    return events


def plough_calendar(source, fetch, today):
    """The Plough and Stars' month calendar: day cells (id='20261218') with rows of a short time
    ("10p", "4-6p") and the band. `months` is how many months to read, via ?month=1&year=2027."""
    events = []
    year, month = today.year, today.month
    for number in range(source.get("months", 2)):
        url = source["url"] + ("" if not number else "?month=%d&year=%d" % (month, year))
        for day, cell in re.findall(r"<div id='(\d{8})' class='day'>(.*?)(?=<div id='\d{8}' class='day'>|$)", fetch(url), re.S):
            when = datetime.strptime(day, "%Y%m%d").date()
            for row in cell.split("class='row'")[1:]:
                clock = re.search(r"flex_item_left'>\s*(\d{1,2})(?::(\d{2}))?(?:-[\d:]+)?\s*([ap])", row)
                name = re.search(r"class='event'>(.*?)</div>", row, re.S)
                if not name:
                    continue
                start = datetime.combine(when, datetime.min.time())
                if clock:
                    hour = int(clock.group(1)) % 12 + (12 if clock.group(3) == "p" else 0)
                    start = start.replace(hour=hour, minute=int(clock.group(2) or 0))
                link = re.search(r'href="([^"]+)"', name.group(1))
                events.append({
                    "venue": source["venue"],
                    "title": clean_text(html.unescape(re.sub(r"<[^>]+>", " ", name.group(1)))),
                    "start": start,
                    "url": link.group(1) if link else None,
                })
        month, year = (1, year + 1) if month == 12 else (month + 1, year)
        if number + 1 < source.get("months", 2):
            time.sleep(1)
    return events


def odeum_events(source, fetch, today):
    """The Greenwich Odeum's Next.js site, whose page data carries each show's date, showTime,
    slug, title and ticket link."""
    page = fetch(source["url"]).replace('\\"', '"')
    events, seen = [], set()
    for chunk in page.split('{"_id":"')[1:]:
        day = re.search(r'"date":"(\d{4}-\d{2}-\d{2})"', chunk)
        title = re.search(r'"title":"((?:[^"\\]|\\.)*)"', chunk)
        slug = re.search(r'"slug":"([^"]+)"', chunk)
        if not (day and title and slug) or slug.group(1) in seen:
            continue
        seen.add(slug.group(1))
        ticket = re.search(r'"ticketUrl":"([^"]+)"', chunk)
        when = datetime.strptime(day.group(1), "%Y-%m-%d").date()
        clocks = [parse_clock(c) for c in re.findall(r'"showTime2?":"([^"]+)"', chunk)] or [None]
        for clock in clocks:  # showTime2 is a second show that night
            events.append({
                "venue": source["venue"],
                "title": clean_text(html.unescape(json.loads('"%s"' % title.group(1)))),
                "start": combine(when, clock),
                "url": urllib.parse.urljoin(source["url"], "/events/" + slug.group(1)),
                "ticket_url": ticket.group(1) if ticket else None,
            })
    return events


def swallow_hill(source, fetch, today):
    """Swallow Hill Music's concert list (FacetWP pages, ?_paged=2 and on) links each show; the show's
    page gives each date's times as "8:00 PM — Daniels Hall at Swallow Hill Music". `rooms` is a
    regex for the rooms to keep (its own halls; it also presents shows elsewhere)."""
    links = []
    for number in range(1, source.get("pages", 4) + 1):
        page = fetch(source["url"] + ("?_paged=%d" % number if number > 1 else ""))
        found = re.findall(r'event-title"><a href="([^"]+/events/[^"]+)"', page)
        links += [link for link in found if link not in links]
        if not found:
            break
    events = []
    for number, url in enumerate(links[:source.get("limit", 45)]):
        time.sleep(1)
        try:
            page = fetch(url)
        except Exception:
            continue
        title = next((item.get("name") for item in json_ld_events(page) if item.get("name")), None)
        if not title:
            continue
        for label, content in re.findall(r"class='tabs__label'[^>]*>([^<]+)</label>\s*<div class='tabs__content'>(.*?)</div>", page, re.S):
            day = parse_month_day(label, today)
            for clock, room in re.findall(r"class='showtime__time'[^>]*>([^<]+?)\s+(?:—|&mdash;|&#8212;)\s+([^<]+)<", content):
                if not day or not re.search(source.get("rooms", "."), room, re.I):
                    continue
                events.append({
                    "venue": source["venue"],
                    "title": clean_text(html.unescape(title)),
                    "start": combine(day, parse_clock(clock)),
                    "url": url,
                })
    return events


def hotel_congress(source, fetch, today):
    """Hotel Congress's calendar (Tucson): schema.org microdata cards, each classed with its room
    ("the-century-room", "club-congress", "plaza-stage"). `rooms` maps those to venue ids, or
    [id, venue info]; other rooms are skipped."""
    events = []
    for card in fetch(source["url"]).split('<div class="single-event ')[1:]:
        room = card.split(" ", 1)[0]
        match = source["rooms"].get(room)
        start = re.search(r'itemprop="startDate" content="([^"]+)"', card)
        title = re.search(r'class="inner_event_name" itemprop="name">(.*?)</div>', card, re.S)
        if not (match and start and title):
            continue
        venue, info = match if isinstance(match, list) else (match, None)
        link = re.search(r'<a href="(https?://[^"]+)"', card)
        image = re.search(r'data-src="([^"]+)"', card)
        events.append({
            "venue": venue,
            "venue_info": info,
            "title": clean_text(html.unescape(re.sub(r"<[^>]+>", " ", title.group(1)))),
            "start": datetime.strptime(start.group(1)[:16], "%Y-%m-%d %H:%M"),
            "ticket_url": link.group(1) if link else None,
            "image": html.unescape(image.group(1)) if image else None,
            "sold_out": "SOLD OUT" in card.upper().split('class="body"')[0],
        })
    return events


def brownbear_calendar(source, fetch, today):
    """Brown Bear Software month calendars (brownbearsw.com/cal/<name>), Sahara Lounge's: each day's
    entry lists "7p Band <br>8p Band". Only lines that start with a time are shows; the rest are
    the booker's notes. `months` is how many months to read."""
    events = []
    year, month = today.year, today.month
    for number in range(source.get("months", 2)):
        page = fetch("%s?Date=%d-%02d-01" % (source["url"], year, month))
        for day, text in re.findall(r"PopupWindow \('[^']+', '(\d{4}/\d{2}/\d{2})'[^>]*>(.*?)</a>", page, re.S):
            when = datetime.strptime(day, "%Y/%m/%d").date()
            for line in re.split(r"<br\s*/?>", text):
                line = clean_text(html.unescape(re.sub(r"<[^>]+>", " ", line)))
                match = re.match(r"(\d{1,2})(?::(\d{2}))?(?:\s*-\s*[\d:]+)?\s*([ap])?m?\.?\s*-?\s+(.+)", line, re.I)
                if not match:
                    continue
                hour = int(match.group(1)) % 12
                if (match.group(3) or "p").lower() == "p" and hour < 12:
                    hour += 12  # bars write "10 The Harms" for 10 pm
                events.append({
                    "venue": source["venue"],
                    "title": match.group(4),
                    "start": datetime.combine(when, datetime.min.time()).replace(hour=hour, minute=int(match.group(2) or 0)),
                })
        month, year = (1, year + 1) if month == 12 else (month + 1, year)
        time.sleep(1)
    return events


def lager_house(source, fetch, today):
    """The Lager House's Angular site keeps every event in its ng-state JSON: name, slug and a UTC
    date_event."""
    page = fetch(source["url"])
    state = re.search(r'<script id="ng-state"[^>]*>(.*?)</script>', page, re.S)
    if not state:
        raise ValueError("no ng-state on the page")
    data = json.loads(html.unescape(state.group(1)))
    events, seen = [], set()
    for value in data.values():
        for item in (value.get("b") if isinstance(value, dict) and isinstance(value.get("b"), list) else []):
            if not isinstance(item, dict) or item.get("id") in seen or item.get("status") != "publish":
                continue
            start = parse_iso(item.get("date_event") or "")
            if not start or not item.get("name"):
                continue
            seen.add(item.get("id"))
            local = start.astimezone(zoneinfo.ZoneInfo(source.get("zone", "America/Detroit")))
            events.append({
                "venue": source["venue"],
                "title": clean_text(html.unescape(item["name"])),
                "start": local.replace(tzinfo=None),
                "url": "%s/%s/%s" % (source["url"].rstrip("/"), local.date().isoformat(), item.get("slug")),
                "image": item.get("image"),
            })
    return events


def _range_start(text):
    """'9:00P - 1:00A' -> (21, 0); '4:00 - 6:00P' and '12 noon-4:00pm' take the end's am/pm."""
    text = re.sub(r"\bnoon\b", "pm", text or "", flags=re.I)
    match = re.match(r"\s*(\d{1,2})(?::(\d{2}))?\s*([ap])?\.?m?\.?(?:\s*(?:-|–|to)\s*\d{1,2}(?::\d{2})?\s*([ap]))?", text, re.I)
    if not match:
        return None
    half = (match.group(3) or match.group(4) or "").lower()
    if not half:
        return None
    hour = int(match.group(1)) % 12
    if half == "p":
        hour += 12
    if match.group(4) and not match.group(3) and half == "p" and int(match.group(1)) > 9 and int(match.group(1)) != 12:
        hour -= 12  # "11:00 - 1:45P" starts in the morning
    return hour, int(match.group(2) or 0)


def broadway_oyster(source, fetch, today):
    """Broadway Oyster Bar's hand-built music page: a "SATURDAY ☆ DECEMBER 19th" heading per day,
    then each act as a Gal-subtitle with a Gal-time like "9:00P - 1:00A / $15 Cover"."""
    events = []
    for block in fetch(source["url"]).split('class="Gal-title">')[1:]:
        day = parse_month_day(html.unescape(block[:120]), today)
        if not day:
            continue
        for name, when in re.findall(r'class="Gal-subtitle">(.*?)</span>.*?class="Gal-time">(.*?)</span>', block, re.S):
            links = re.findall(r'href="(https://[^"]*ticketspice[^"]*)"', block)
            events.append({
                "venue": source["venue"],
                "title": clean_text(html.unescape(re.sub(r"<[^>]+>", " ", name))),
                "start": combine(day, _range_start(when)),
                "ticket_url": links[0] if len(links) == 1 else None,
            })
    return events


def calendar_events_var(source, fetch, today):
    """Pages that keep a FullCalendar list in `var calendarEvents = "[...]"` (Blue Strawberry):
    id, title, show (a subtitle), start "YYYY-MM-DD HH:MM", DetailUrl, show_cover, event_type."""
    page = fetch(source["url"])
    match = re.search(r'var calendarEvents = "((?:[^"\\]|\\.)*)"', page)
    if not match:
        raise ValueError("no calendarEvents on the page")
    events = []
    for item in json.loads(json.loads('"%s"' % match.group(1))):
        if item.get("event_type") == "PRIVATE" or item.get("show_status") == "CANCELED":
            continue
        cover = item.get("show_cover")
        events.append({
            "venue": source["venue"],
            "title": clean_text(html.unescape(item.get("title") or "")),
            "start": datetime.strptime(item["start"][:16], "%Y-%m-%d %H:%M"),
            "url": item.get("DetailUrl"),
            "ticket_url": item.get("TicketUrl"),
            "image": urllib.parse.urljoin(source["url"], "/uploads/show/" + cover) if cover and source.get("images") else None,
        })
    return events


def carbonhouse_venue(source, fetch, today):
    """Carbonhouse ticketing sites (MetroTix): a venue page lists runs, and each run's detail page
    lists every performance as "Wed. January 6, 2027 / 7:30 PM". `link` keeps the detail pages wanted."""
    page = fetch(source["url"])
    links = []
    for link in re.findall(r'href="(%s)"' % source["link"], page):
        if link not in links:
            links.append(link)
    events = []
    for url in links[:source.get("limit", 30)]:
        time.sleep(1)
        try:
            detail = fetch(url)
        except Exception:
            continue
        title = re.search(r'<h1[^>]*>(.*?)</h1>', detail, re.S) or re.search(r"<title>([^<|]+)", detail)
        image = re.search(r'<meta property="og:image" content="([^"]+)"', detail)
        text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", detail))
        seen = set()
        for month, day, year, clock in re.findall(r"(January|February|March|April|May|June|July|August|September|October|November|December)\s+(\d{1,2})\s*,\s*(\d{4})\s*/\s*(\d{1,2}:\d{2}\s*[AP]M)", text):
            start = combine(datetime.strptime("%s %s %s" % (month, day, year), "%B %d %Y").date(), parse_clock(clock))
            if start in seen:
                continue
            seen.add(start)
            events.append({
                "venue": source["venue"],
                "title": clean_text(html.unescape(re.sub(r"<[^>]+>", " ", title.group(1)))) if title else url,
                "start": start,
                "url": url,
                "image": image.group(1) if image else None,
            })
    return events


def showare_xml(source, fetch, today):
    """ShoWare box offices publish an XML feed: Event > Performances > Performance with
    PerformanceName, PerformanceDateTime "1/20/2027 7:30:00 PM", PerformanceURL, PerformanceStatus
    and VenueName. `place` is a regex for the VenueName to keep."""
    events = []
    for performance in re.findall(r"<Performance>(.*?)</Performance>", fetch(source["url"]), re.S):
        field = lambda name: html.unescape((re.search(r"<%s>([^<]*)</%s>" % (name, name), performance) or [None, ""])[1]).strip()
        if source.get("place") and not re.search(source["place"], field("VenueName"), re.I):
            continue
        try:
            start = datetime.strptime(field("PerformanceDateTime"), "%m/%d/%Y %I:%M:%S %p")
        except ValueError:
            continue
        events.append({
            "venue": source["venue"],
            "title": clean_text(html.unescape(field("PerformanceName"))),
            "start": start,
            "ticket_url": field("PerformanceURL") or None,
            "sold_out": "sold out" in field("PerformanceStatus").lower(),
        })
    return events


def sugar_calendar(source, fetch, today):
    """Sugar Calendar's event-list block (WordPress): each event has an h4 title link and a
    <time datetime="2026-12-18T20:00:00-0600">."""
    events = []
    for card in fetch(source["url"]).split("event-list-block__event__title")[1:]:
        link = re.search(r'<a href="([^"]+)">(.*?)</a>', card, re.S)
        when = re.search(r'datetime="(\d{4}-\d{2}-\d{2}T\d{2}:\d{2})', card)
        if not (link and when):
            continue
        events.append({
            "venue": source["venue"],
            "title": clean_text(html.unescape(re.sub(r"<[^>]+>", " ", link.group(2)))),
            "start": datetime.strptime(when.group(1), "%Y-%m-%dT%H:%M"),
            "url": link.group(1),
        })
    return events


def simpletix_pinboard(source, fetch, today):
    """SimpleTix's embedded "pin board" widget; the page names the store's applicationId and the
    widget reads contact.simpletix.com/Calendar/GetPinBoard. Cards give the title, a
    "Fri, Dec 18, 2026 7:00 PM" line, an image and category badges, which `category_map`
    [[pattern, category], ...] reads."""
    query = urllib.parse.urlencode({"applicationId": source["application"], "searchText": "", "dateTime": "",
                                    "isLimitedEvent": "true", "openEventPageType": "1", "isDisplayEventCategory": "1",
                                    "selectedEventCategories": "", "limit": "50", "affiliate": "", "activeTab": ""})
    events = []
    for card in fetch("https://contact.simpletix.com/Calendar/GetPinBoard?" + query).split('class="upc-card"')[1:]:
        title = re.search(r'title="([^"]+)"', card)
        link = re.search(r'href="([^"]+)"', card)
        when = re.search(r"smt-event_date_time\">\s*<p>\s*[A-Za-z]{3}, ([A-Za-z]{3} \d{1,2}, \d{4} \d{1,2}:\d{2} [AP]M)", card)
        if not (title and when):
            continue
        image = re.search(r"background-image:url\('([^']+)'\)", card)
        badges = " ".join(re.findall(r'smt-badge-label[^"]*">([^<]+)<', card))
        events.append({
            "venue": source["venue"],
            "title": clean_text(html.unescape(title.group(1))),
            "start": datetime.strptime(when.group(1), "%b %d, %Y %I:%M %p"),
            "url": html.unescape(link.group(1)) if link else None,
            "image": image.group(1) if image else None,
            "category_guess": next((c for pattern, c in source.get("category_map", [])
                                    if re.search(pattern, html.unescape(badges), re.I)), None),
        })
    return events


def text_schedule(source, fetch, today):
    """A month schedule typed out as text (Bamboulas): a "DECEMBER 4" line opens each day, then
    each act's name is followed by its hours, "4:30PM-8:30PM". Names typed with stray capitals
    are re-cased."""
    page = fetch(source["url"])
    lines = []
    for piece in re.split(r"<[^>]+>", page):
        for line in html.unescape(piece).split("\n"):
            line = line.strip()
            if line and len(line) < 120 and not re.match(r"[{.@]|var |window|function", line):
                lines.append(line)
    events, day, name = [], None, None
    for line in lines:
        heading = re.match(r"(january|february|march|april|may|june|july|august|september|october|november|december)\s+(\d{1,2})$", line, re.I)
        if heading:
            month = datetime.strptime(heading.group(1)[:3].title(), "%b").month
            day, name = date(infer_year(month, int(heading.group(2)), today), month, int(heading.group(2))), None
            continue
        clock = _range_start(line) if re.match(r"\d{1,2}(?::\d{2})?\s*(?:[ap]\.?m|noon|-)", line, re.I) else None
        if clock and day and name:
            events.append({"venue": source["venue"], "title": name, "start": combine(day, clock)})
            name = None
        elif day and not re.match(r"(open|closed)\b|[a-z]*day$|\d", line, re.I):
            name = line
            if not re.search(r"[a-z]", name) or re.search(r"[a-z][A-Z]|^[a-z]", name):
                name = re.sub(r"[A-Za-z]+(?:'[A-Za-z]+)?", lambda m: m.group(0)[0].upper() + m.group(0)[1:].lower(), name)
            name = clean_text(name)
    return events



def piecal_events(source, fetch, today):
    """WordPress sites using the Pie Calendar plugin (Skyway Theatre): the page hands FullCalendar
    every event as JSON in `eventSources: [[{title, start, permalink, ...}]]`."""
    page = fetch(source["url"])
    at = page.find("eventSources: [")
    if at < 0:
        raise ValueError("no Pie Calendar data found")
    items, _ = json.JSONDecoder().raw_decode(page, at + len("eventSources: "))
    events = []
    for group in items:
        for item in group if isinstance(group, list) else [group]:
            start = parse_iso(item.get("start"))
            if not start or start.date() < today:
                continue
            events.append({
                "venue": source["venue"],
                "title": clean_text(html.unescape(item.get("title") or "")),
                "start": start,
                "url": item.get("permalink") or source["url"],
            })
    return events


def club331(source, fetch, today):
    """The 331 Club's home-page calendar: one `class="event"` block per day (month and date spans),
    each column a set like "Act<br>Act<br>9:30pm". The acts become the title."""
    events = []
    for block in fetch(source["url"]).split('<div class="event">')[1:]:
        when = re.search(r'class="month">([^<]+)</span>\s*<span class="date">(\d+)<', block)
        if not when:
            continue
        day = parse_month_day("%s %s" % (when.group(1), when.group(2)), today)
        if not day:
            continue
        for column in re.findall(r'<div class="column">(.*?)</div>', block, re.S):
            lines = [clean_text(html.unescape(re.sub(r"<[^>]+>", "", line))) for line in re.split(r"<br\s*/?>|</p>\s*<p>", column)]
            lines = [line for line in lines if line]
            clock = None
            if lines and re.match(r"\d{1,2}(:\d\d)?\s*(-\s*\d{1,2}(:\d\d)?\s*)?[ap]\.?m", lines[-1], re.I):
                clock = _range_start(lines.pop())
            if not lines:
                continue
            events.append({
                "venue": source["venue"],
                "title": ", ".join(lines),
                "start": combine(day, clock),
                "url": source["url"],
            })
    return events


def show_times_pages(source, fetch, today):
    """Chanhassen Dinner Theatres: the WordPress API lists each concert, comedy and drag show
    (`types`: post type -> category), and each show's page has a show-times table of
    "2026-12-26 | dinner seating | 7:30PM" rows. Only the newest `limit` posts of each type are read."""
    base = source["url"].rstrip("/")
    events = []
    for post_type, category in source["types"].items():
        listing = json.loads(fetch("%s/wp-json/wp/v2/%s?per_page=%d&_fields=link,title" % (base, post_type, source.get("limit", 20))))
        for post in listing:
            time.sleep(1)
            try:
                page = fetch(post["link"])
            except Exception:
                continue
            table = page.split("show-times-table", 1)
            if len(table) < 2:
                continue
            image = re.search(r'<meta property="og:image" content="([^"]+)"', page)
            for row in re.findall(r"<tr[^>]*>(.*?)</tr>", table[1].split("</table>", 1)[0], re.S):
                cells = [clean_text(re.sub(r"<[^>]+>", "", cell)) for cell in re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)]
                if len(cells) < 2 or not re.match(r"\d{4}-\d\d-\d\d$", cells[0]):
                    continue
                day = date.fromisoformat(cells[0])
                if day < today:
                    continue
                events.append({
                    "venue": source["venue"],
                    "title": clean_text(html.unescape(post["title"]["rendered"])),
                    "start": combine(day, parse_clock(cells[-1])),
                    "url": post["link"],
                    "image": image.group(1) if image else None,
                    "category": category,
                })
    return events


def wix_event_data(source, fetch, today):
    """Wix sites whose event widget shows cards without times (Le Mondo, Bootleggers): the page's
    embedded data has each event's scheduling (UTC start and time zone), title and slug.
    `prefixes` maps a leading "MUSIC:" style label to a category and drops it from the title."""
    page = fetch(source["url"])
    base = re.match(r"https?://[^/]+", source["url"]).group(0)
    prefixes = source.get("prefixes", {})
    events, seen = [], set()
    pattern = (r'"scheduling":\{"config":\{"scheduleTbd":(true|false),"startDate":"([^"]+)"[^{}]*?"timeZoneId":"([^"]+)"'
               r'.*?\},"title":"((?:[^"\\]|\\.)*)".*?"slug":"([^"]+)"')
    for tbd, start, zone, title, slug in re.findall(pattern, page, re.S):
        when = datetime.fromisoformat(start.replace("Z", "+00:00")).astimezone(ZoneInfo(zone.replace("\\/", "/"))).replace(tzinfo=None)
        if when.date() < today or slug in seen:
            continue
        seen.add(slug)
        name = clean_text(html.unescape(json.loads('"%s"' % title)))
        event = {"venue": source["venue"], "title": name, "start": when,
                 "url": "%s/events/%s" % (base, slug)}
        label = re.match(r"([A-Z][A-Z /&]+):\s*(.+)", name)
        if label:
            event["title"] = label.group(2).strip()
            for word, category in prefixes.items():
                if re.search(word, label.group(1), re.I):
                    event["category_guess"] = category
                    break
        if tbd == "true":
            event["start"] = datetime.combine(when.date(), datetime.min.time())
        events.append(event)
    if not events and '"scheduling"' not in page:
        raise ValueError("no Wix event data found")
    return events


def event_previews(source, fetch, today):
    """Powder Mountain's venue pages: each act's name beside a <time> tag holding its UTC start."""
    zone = ZoneInfo(source.get("zone", "America/Denver"))
    page = fetch(source["url"])
    events = []
    for title, start in re.findall(r'eventPreviewInline_title__\w+">(.*?)</p>.*?<time dateTime="([^"]+)"', page, re.S):
        when = datetime.fromisoformat(start.replace("Z", "+00:00")).astimezone(zone)
        if when.date() >= today:
            events.append({"venue": source["venue"], "title": clean_text(html.unescape(title)), "start": when,
                           "url": source["url"]})
    return events


# In the order a show in several genres is filed: a musical comedy is theater, a silent film with the symphony is music.
CENTERTIX_GENRES = [("symphony", "music"), ("opera", "theater"), ("film", "film"), ("theater", "theater"),
                    ("dance", "theater"), ("music", "music"), ("comedy", "comedy"), ("spoken-word", "talk")]


def centertix(source, fetch, today):
    """CenterTix, the box office for Anchorage's downtown halls. The genre pages give the category,
    and each event page's JSON-LD holds one entry per performance. That JSON is malformed, so its
    fields are read one at a time. Its start times are local, whatever offset they carry.
    `places` {pattern: [id, info]} names the halls; events anywhere else are left out, and so are
    talks, except those whose title matches `storytelling`."""
    kinds = {}
    for genre, category in CENTERTIX_GENRES:
        try:
            page = fetch("%s/genres/%s" % (source["url"], genre))
        except urllib.error.HTTPError:
            continue
        for link in re.findall(r'\bevent_url: "([^"]+)"', page):
            kinds.setdefault(link, category)
        time.sleep(1)
    events = []
    for link in list(dict.fromkeys(re.findall(r'"event_url": "([^"]+)"', fetch(source["url"]))))[:source.get("limit", 80)]:
        if link not in kinds:  # community meetings, classes and school programs
            continue
        time.sleep(1)
        try:
            page = fetch(link)
        except Exception:
            continue
        for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', page, re.S):
            title = re.search(r'"@type": "Event",\s*"name": "([^"]+)"', block)
            hall = re.search(r'"location": \{\s*"@type": "Place",\s*"name": "([^"]+)"', block)
            image = re.search(r'"image": "([^"]+)"', block)
            hall = html.unescape(hall.group(1)) if hall else ""
            place = next((v for pattern, v in source["places"].items() if re.search(pattern, hall, re.I)), None)
            if not (title and place):
                continue
            category = kinds[link]
            if category == "talk":
                if not re.search(source.get("storytelling", "$^"), title.group(1), re.I):
                    continue
                category = "theater"
            for start in re.findall(r'"startDate": "(\d{4}-\d{2}-\d{2}T\d{2}:\d{2})', block):
                start = datetime.fromisoformat(start)
                if start.date() >= today:
                    events.append({"venue": place[0], "venue_info": place[1], "title": clean_text(html.unescape(title.group(1))),
                                   "start": start, "category": category, "url": link, "ticket_url": link,
                                   "image": image.group(1) if image else None, "cancelled": "EventCancelled" in block})
    return events


def performance_calendar(source, fetch, today):
    """Theatrikos: each show's page has a month calendar whose days are marked with their midnight
    as a Unix time, with the performances' times inside."""
    zone = ZoneInfo(source["zone"])
    base = re.match(r"https?://[^/]+", source["url"]).group(0)
    slugs = dict.fromkeys(re.findall(r'href="(?:%s)?(/events/[a-z0-9-]+)/?"' % re.escape(base), fetch(source["url"])))
    events = []
    for slug in list(slugs)[:source.get("limit", 20)]:
        if slug == "/events/feed":
            continue
        time.sleep(1)
        try:
            page = fetch(base + slug + "/")
        except Exception:
            continue
        title = re.search(r'<meta property="og:title" content="([^"]+)"', page) or re.search(r"<title>([^<]+)</title>", page)
        image = re.search(r'<meta property="og:image" content="([^"]+)"', page)
        for stamp, day in re.findall(r"<section id='day-(\d+)'(.*?)(?=<section id='day-|$)", page, re.S):
            when = datetime.fromtimestamp(int(stamp), zone).date()
            for link, clock in re.findall(r'class="buy-link" href="([^"]+)"[^>]*>\s*([^<]+?)\s*</a>', day):
                if when >= today and parse_clock(clock):
                    events.append({"venue": source["venue"], "title": clean_text(html.unescape(title.group(1)).split(" | ")[0]),
                                   "start": combine(when, parse_clock(clock)), "url": base + slug + "/",
                                   "ticket_url": html.unescape(link), "image": image.group(1) if image else None})
    return events


def valentine_theatre(source, fetch, today):
    """Toledo's Valentine Theatre, built in Framer: each card has the date, the time, the title and
    a subtitle, inside a link to its tickets. Cards repeat for each series and screen size."""
    events, seen = [], set()
    cards = re.split(r'data-framer-name="date-time"', fetch(source["url"]))
    for before, card in zip(cards, cards[1:]):
        words = [clean_text(html.unescape(re.sub(r"<[^>]+>", "", w)))
                 for w in re.findall(r"<(?:h\d|p)\b[^>]*>(.*?)</(?:h\d|p)>", card, re.S)]
        words = [w for w in words if w and w != "\u2022"]
        day = re.match(r"\w+day, (\w+ \d{1,2}, \d{4})$", words[0]) if len(words) > 2 else None
        clock = parse_clock(words[1]) if day else None
        if not clock:
            continue
        start = combine(datetime.strptime(day.group(1), "%B %d, %Y").date(), clock)
        if start.date() < today or (start, words[2]) in seen:
            continue
        seen.add((start, words[2]))
        tickets = re.findall(r'href="(https://www\.etix\.com/[^"]+)"', before)
        events.append({"venue": source["venue"], "title": words[2], "start": start, "url": source["url"],
                       "ticket_url": tickets[-1] if tickets else source["url"],
                       "category": "film" if "Silver Screen Classics" in words[3:6] else None})
    return events


def loony_bin(source, fetch, today):
    """The Loony Bin comedy clubs (Little Rock, Wichita), on StandupMedia: each comic's block lists
    every show as "Wednesday, February 3" and "Doors: 7:00 PM / Show: 8:00 PM"."""
    events = []
    for block in fetch(source["url"]).split('<div class="schedule">')[1:]:
        name = re.search(r"<h3>(.*?)</h3>", block, re.S)
        if not name:
            continue
        image = re.search(r'<img[^>]+src="([^"]+)"', block)
        for day, clock, rest in re.findall(r"performanceDate'>([^<]+)</div>.*?Show: ([^<]+)<(.*?)(?=performanceDate'|$)", block, re.S):
            when = parse_month_day(day, today)
            if not when or when < today:
                continue
            ticket = re.search(r"href='(https?://[^']+)'", rest)
            events.append({"venue": source["venue"], "title": clean_text(html.unescape(name.group(1))),
                           "start": combine(when, parse_clock(clock)), "url": source["url"],
                           "ticket_url": html.unescape(ticket.group(1)) if ticket else source["url"],
                           "image": urllib.parse.urljoin(source["url"], image.group(1)) if image else None})
    return events


def tickera_posts(source, fetch, today):
    """Rev Room, on WordPress with Tickera: each event is a post whose text gives the date and times
    ("SATURDAY JANUARY 16, 2027 Doors 7pm Showtime 8pm"). Newest posts come first."""
    events = []
    for post in json.loads(fetch(source["url"] + "/wp-json/wp/v2/tc_events?per_page=60")):
        text = clean_text(html.unescape(re.sub(r"<[^>]+>", " ", post["content"]["rendered"])))
        day = re.search(r"\b[A-Z][a-z]+ \d{1,2}, \d{4}", text.title())
        try:
            day = datetime.strptime(day.group(0), "%B %d, %Y").date() if day else None
        except ValueError:
            continue
        if not day or day < today:
            continue
        clock = (re.search(r"show(?:time)?\W{0,4}(\d{1,2}):?(\d{2})?\s*([ap])m", text, re.I)
                 or re.search(r"doors\W{0,4}(\d{1,2}):?(\d{2})?\s*([ap])m", text, re.I))
        images = (post.get("yoast_head_json") or {}).get("og_image") or [{}]
        events.append({"venue": source["venue"], "title": clean_text(html.unescape(post["title"]["rendered"])),
                       "start": combine(day, parse_clock("%s:%s %sm" % (clock.group(1), clock.group(2) or "00", clock.group(3))) if clock else None),
                       "url": post["link"], "ticket_url": post["link"], "image": images[0].get("url")})
    return events


ONSTAGE_CATEGORIES = [("comedy", "comedy"), ("theat|musical|drama|dance|holiday|youth|family", "theater"), ("concert|music", "music"), ("film", "film")]


def onstage_savannah(source, fetch, today):
    """OnStage Savannah, the local theaters' shared calendar. The page embeds every event, with its
    venue's address and each performance."""
    text = "".join(json.loads('"%s"' % part) for part in
                   re.findall(r'self\.__next_f\.push\(\[1,"((?:[^"\\]|\\.)*)"\]\)', fetch(source["url"])))
    decoder, items = json.JSONDecoder(), {}
    for match in re.finditer(r'\{"_id":"[^"]+","[a-z]', text):
        item = decoder.raw_decode(text, match.start())[0]
        if "startDate" in item:  # null when the performances are listed one by one
            items[item["_id"]] = item
    zone = ZoneInfo("America/New_York")
    base = re.match(r"https?://[^/]+", source["url"]).group(0)
    events = []
    for item in items.values():
        place = item.get("venue") or {}
        name = clean_text(place.get("name"))
        if not name:
            continue
        kinds = " ".join(c["title"] for c in item.get("categories") or [])
        venue = (source.get("venue_map") or {}).get(slugify(name), slugify(name))
        address = ", ".join(x for x in (place.get("address"), place.get("city"), place.get("state")) if x)
        for when in [d.get("dateTime") for d in item.get("showDates") or []] or [item["startDate"]]:
            start = parse_iso(when) if when else None
            if not start:
                continue
            start = start.astimezone(zone) if start.tzinfo else start
            if start.date() < today:
                continue
            link = "%s/events/%s" % (base, item["slug"]["current"])
            image = ((item.get("featuredImage") or {}).get("asset") or {}).get("url")
            events.append({"venue": venue, "venue_info": {"name": name, "address": address}, "title": clean_text(item["title"]),
                           "start": start, "url": link, "ticket_url": item.get("ticketUrl") or link, "image": image,
                           "category_guess": next((c for pattern, c in ONSTAGE_CATEGORIES if re.search(pattern, kinds, re.I)), None)})
    return events


def victory_north(source, fetch, today):
    """Victory North's lineup: one <article> per show, with "Jan 14 / 8:00 PM ET / Rock" above the title."""
    events = []
    for card in re.findall(r"<article\b[^>]*data-performance.*?</article>", fetch(source["url"]), re.S):
        when = re.search(r"<p[^>]*>\s*([A-Z][a-z]{2} \d{1,2}) / ([^/<]+) / ([^<]+)</p>", card)
        title = re.search(r"<h3[^>]*>(.*?)</h3>", card, re.S)
        day = parse_month_day(when.group(1), today) if when else None
        if not (title and day) or day < today:
            continue
        links = re.findall(r'href="([^"]+)"', card)
        image = re.search(r'<img[^>]+src="([^"]+)"', card)
        events.append({"venue": source["venue"], "title": clean_text(html.unescape(re.sub(r"<[^>]+>", "", title.group(1)))),
                       "category_guess": {"Comedy": "comedy", "Variety/DJ": "party"}.get(when.group(3).strip(), "music"),
                       "start": combine(day, parse_clock(when.group(2))), "url": urllib.parse.urljoin(source["url"], links[0]),
                       "ticket_url": html.unescape(links[-1]) if links[-1].startswith("http") else None,
                       "image": image.group(1) if image else None})
    return events


def capri_captions(source, fetch, today):
    """Montgomery's Capri Theatre: a caption under each poster gives the title, then a run
    ("January 8-11" and "FRI-SAT-SUN-MON: 4:00 & 7:00") or single dates ("Thursday, January 14 @ 7:00")."""
    events, seen = [], set()

    def add(title, day, clock, image):
        hour, minute = (int(n) for n in clock.split(":"))
        start = combine(day, (hour + 12 if hour < 11 else hour, minute))
        if day >= today and start not in seen:
            seen.add(start)
            events.append({"venue": source["venue"], "title": title, "start": start, "url": source["url"],
                           "ticket_url": source["url"], "image": image})

    page, at = fetch(source["url"]), 0
    for caption in re.finditer(r'<div class="image-caption">(.*?)</div>', page, re.S):
        images = re.findall(r'data-image="([^"]+)"|\ssrc="(https://images\.squarespace-cdn[^"]+)"', page[at:caption.start()])
        image = next(filter(None, images[-1])) if images else None
        at = caption.end()
        lines = [clean_text(html.unescape(re.sub(r"<[^>]+>", " ", line)))
                 for line in re.split(r"<br\s*/?>|</p>", caption.group(1))]
        lines = [line for line in lines if line]
        if len(lines) < 2:
            continue
        run = re.match(r"([A-Z][a-z]+ \d{1,2})\s*[-\u2013]\s*([A-Z][a-z]+ )?(\d{1,2})$", lines[1])
        times = next((re.findall(r"\d{1,2}:\d\d", line) for line in lines if re.match(r"(MON|TUE|WED|THU|FRI|SAT|SUN)\b.*:", line)), [])
        days = next((re.findall(r"MON|TUE|WED|THU|FRI|SAT|SUN", line.split(":")[0]) for line in lines
                     if re.match(r"(MON|TUE|WED|THU|FRI|SAT|SUN)\b.*:", line)), [])
        first = parse_month_day(run.group(1), today) if run else None
        if first:
            last = parse_month_day("%s %s" % ((run.group(2) or run.group(1).split()[0]).strip(), run.group(3)), today)
            for offset in range((last - first).days + 1 if last and last >= first else 0):
                day = first + timedelta(days=offset)
                if day.strftime("%a").upper() in days:
                    for clock in times:
                        add(lines[0], day, clock, image)
        else:
            for line in lines[1:]:
                single = re.match(r"\w+day, ([A-Z][a-z]+ \d{1,2}) @ (\d{1,2}:\d\d)", line)
                day = parse_month_day(single.group(1), today) if single else None
                if day:
                    add(lines[0], day, single.group(2), image)
    return events


def opening_nights(source, fetch, today):
    """FSU's Opening Nights series: each show's page lists its performances, and its JSON-LD names the
    hall. robots.txt asks for ten seconds between requests. `places` {pattern: [id, info]} names the halls."""
    links = dict.fromkeys(re.findall(r'href="(https?://[^"]+/show-details/[a-z0-9-]+)"', fetch(source["url"])))
    events = []
    for link in list(links)[:source.get("limit", 20)]:
        time.sleep(10)
        try:
            page = fetch(link)
        except Exception:
            continue
        show = next(iter(json_ld_events(page)), None)
        hall = str(((show or {}).get("location") or {}).get("name") or "")
        place = next((v for pattern, v in source["places"].items() if re.search(pattern, hall, re.I)), None)
        if not place:
            continue
        for row in page.split('class="dr-event-date"')[1:]:
            day = re.search(r"<p>\s*([A-Z][a-z]{2} \d{1,2}, \d{4})\s*</p>", row)
            clock = re.search(r'class="dr-event-time">\s*<p>(.*?)</p>', row, re.S)
            day = datetime.strptime(day.group(1), "%b %d, %Y").date() if day else None
            if day and day >= today:
                events.append({"venue": place[0], "venue_info": place[1], "title": clean_text(html.unescape(show["name"])),
                               "start": combine(day, parse_clock(clock.group(1)) if clock else None), "url": link,
                               "ticket_url": link, "image": image_url(show.get("image"))})
    return events


def hennepin_venue(source, fetch, today):
    """Hennepin Arts venue pages (the Dudley Riggs Theatre, home of the Brave New Workshop): the page
    links each run, and each run's page lists every performance as "Thursday, December 17 at 7:30 PM".
    Runs whose JSON-LD location is not `place` are left out."""
    base = re.match(r"https?://[^/]+", source["url"]).group(0)
    links = []
    for slug in re.findall(r'href="(/events/[a-z0-9-]+)"', fetch(source["url"])):
        if slug != "/events/broadway" and slug not in links:
            links.append(slug)
    events = []
    for slug in links[:source.get("limit", 20)]:
        time.sleep(1)
        try:
            page = fetch(base + slug)
        except Exception:
            continue
        location = re.search(r'"location":\{"@type":"Place","name":"([^"]+)"', page)
        if source.get("place") and not (location and re.search(source["place"], location.group(1))):
            continue
        title = re.search(r'<meta property="og:title" content="([^"]+)"', page)
        image = re.search(r'<meta property="og:image" content="([^"]+)"', page)
        seen = set()
        for row in page.split('class="performance flex')[1:]:
            when = re.search(r'performance--date[^>]*>([^<]+)<', row)
            if not when:
                continue
            text = html.unescape(when.group(1))
            day = parse_month_day(re.sub(r"^\w+,\s*", "", text.split(" at ")[0]), today)
            clock = parse_clock(text.split(" at ")[-1]) if " at " in text else None
            if not day or (day, clock) in seen:
                continue
            seen.add((day, clock))
            ticket = re.search(r'<a[^>]+href="(https?://[^"]+)"', row.split('class="performance flex')[0])
            events.append({
                "venue": source["venue"],
                "title": clean_text(html.unescape(title.group(1))) if title else slug,
                "start": combine(day, clock),
                "url": base + slug,
                "ticket_url": ticket.group(1) if ticket else base + slug,
                "image": html.unescape(image.group(1)) if image else None,
                "sold_out": "sold out" in row[:3000].lower(),
            })
    return events


def drupal_month_events(source, fetch, today):
    """The Bishop's Drupal event list: /events for this month, then /events/YYYY-MM for the next
    `months`. Each node has a show-title link, an optional subtitle ("w/ ..."), the-date and the-time."""
    events = []
    month = today.replace(day=1)
    for n in range(source.get("months", 3)):
        url = source["url"] if n == 0 else "%s/%s" % (source["url"].rstrip("/"), month.strftime("%Y-%m"))
        try:
            page = fetch(url)
        except Exception:
            break
        for node in page.split('class="node node-event')[1:]:
            link = re.search(r'class="show-title" href="([^"]+)"', node)
            title = re.search(r'class="title[^"]*"[^>]*>\s*(.*?)\s*</h2>', node, re.S)
            when = re.search(r'the-date[^"]*">([^<]+)<', node)
            clock = re.search(r'the-time[^"]*">([^<]+)<', node)
            if not (link and title and when):
                continue
            day = parse_month_day(re.sub(r"^\w+,\s*", "", re.sub(r"(\d)(st|nd|rd|th)\b", r"\1", when.group(1))), month)
            if not day or day < today:
                continue
            subtitle = re.search(r'field-name-field-subtitle.*?field-item[^>]*>(.*?)</div>', node, re.S)
            name = clean_text(html.unescape(re.sub(r"<[^>]+>", "", title.group(1))))
            if subtitle:
                name += " " + clean_text(html.unescape(re.sub(r"<[^>]+>", "", subtitle.group(1))))
            image = re.search(r'<img[^>]+src="([^"]+)"', node)
            url = urllib.parse.urljoin(source["url"], link.group(1))
            events.append({"venue": source["venue"], "title": name,
                           "start": combine(day, parse_clock(clock.group(1)) if clock else None),
                           "url": url, "ticket_url": url, "image": image.group(1) if image else None})
        month = (month + timedelta(days=32)).replace(day=1)
    seen, unique = set(), []
    for event in events:
        if (event["url"], event["start"]) not in seen:
            seen.add((event["url"], event["start"]))
            unique.append(event)
    return unique


def lucy_grid(source, fetch, today):
    """Lucy CMS month grids (The Music Settlement's calendar, home of the Bop Stop): /events/YYYY/MM,
    each event a `<div class="event">` with category classes, a time, and a link
    /events/YYYY/MM/DD/slug. `category_class` keeps one room's events; `trim` cleans titles."""
    events = []
    month = today.replace(day=1)
    for _ in range(source.get("months", 3)):
        page = fetch("%s/%s" % (source["url"].rstrip("/"), month.strftime("%Y/%m")))
        for block in page.split('<div class="event">')[1:]:
            if source.get("category_class") and 'class="%s"' % source["category_class"] not in block.split("</ul>")[0]:
                continue
            link = re.search(r'<p class="title"><a href="(/[^"]*?/(\d{4})/(\d{2})/(\d{2})/[^"]+)"[^>]*>(.*?)</a>', block, re.S)
            if not link:
                continue
            day = date(int(link.group(2)), int(link.group(3)), int(link.group(4)))
            if day < today:
                continue
            clock = re.search(r'<p class="time">([^<]+)</p>', block)
            image = re.search(r"background-image: url\(([^)]+)\)", block)
            url = urllib.parse.urljoin(source["url"], link.group(1))
            title = clean_text(html.unescape(re.sub(r"<[^>]+>", "", link.group(5))))
            sold_out = bool(re.match(r"\(sold out\)\s*", title, re.I))
            events.append({"venue": source["venue"], "title": re.sub(r"^\(sold out\)\s*", "", title, flags=re.I),
                           "start": combine(day, parse_clock(clock.group(1)) if clock else None),
                           "url": url, "ticket_url": url, "image": image.group(1) if image else None,
                           "sold_out": sold_out})
        month = (month + timedelta(days=32)).replace(day=1)
    return events


def json_ld_months(source, fetch, today):
    """Month calendar pages that carry every performance as JSON-LD (Great Lakes Theater's
    /calendar/YYYY/MM, for `months` months). Times are local; the offset is dropped."""
    events, seen = [], set()
    month = today.replace(day=1)
    for _ in range(source.get("months", 4)):
        page = fetch("%s/%s" % (source["url"].rstrip("/"), month.strftime("%Y/%m")))
        month = (month + timedelta(days=32)).replace(day=1)
        for item in json_ld_events(page):
            start = parse_iso(item.get("startDate"))
            if not start or not item.get("name"):
                continue
            start = start.replace(tzinfo=None)
            if start.date() < today or (item.get("name"), start) in seen:
                continue
            seen.add((item.get("name"), start))
            events.append({"venue": source["venue"], "title": clean_text(html.unescape(item["name"])), "start": start,
                           "url": item.get("url") or source["url"], "ticket_url": item.get("url"),
                           "image": image_url(item.get("image")),
                           "cancelled": "cancel" in str(item.get("eventStatus", "")).lower()})
    return events


def spotapps_events(source, fetch, today):
    """SpotApps restaurant sites' events page (The Treehouse): each card carries
    data-event-recurrence-type, data-event-start-date and data-event-start-time. Repeating
    nights (karaoke, weekly music) are left out; one-off shows are kept."""
    events = []
    for card in fetch(source["url"]).split('class="event-calendar-card')[1:]:
        kind = re.search(r'data-event-recurrence-type="([^"]*)"', card)
        start = re.search(r'data-event-start-date="(\d{4}-\d{2}-\d{2})', card)
        clock = re.search(r'data-event-start-time="(\d{1,2}):(\d{2})"', card)
        title = re.search(r"<h2>(.*?)</h2>", card, re.S)
        if not (start and title) or (kind and kind.group(1) != "Does not Repeat"):
            continue
        day = date.fromisoformat(start.group(1))
        if day < today:
            continue
        image = re.search(r'<img[^>]+src="([^"]+)"', card)
        events.append({"venue": source["venue"], "title": clean_text(html.unescape(re.sub(r"<[^>]+>", "", title.group(1)))),
                       "start": combine(day, (int(clock.group(1)), int(clock.group(2))) if clock else None),
                       "url": source["url"],
                       "image": urllib.parse.urljoin("https:", image.group(1)) if image else None})
    return events


def elevent_next(source, fetch, today):
    """Cinemas on Elevent's Next.js sites (Kan-Kan Cinema): the page's streamed data holds
    `initialData.nowShowing`, each film with its showtimes (UTC, with the venue's time zone).
    About a week of showtimes is published at a time."""
    page = fetch(source["url"])
    stream = "".join(json.loads(part) for part in re.findall(r'self\.__next_f\.push\(\[1,("(?:[^"\\]|\\.)*")\]\)', page))
    at = stream.find('"initialData":')
    if at < 0:
        raise ValueError("no Elevent showtimes found")
    data, _ = json.JSONDecoder().raw_decode(stream, at + len('"initialData":'))
    base = re.match(r"https?://[^/]+", source["url"]).group(0)
    kinds = source.get("event_types", {"film": "film", "live music": "music", "comedy": "comedy"})
    events = []
    for film in data.get("nowShowing") or []:
        name = clean_text(film.get("name") or "")
        if name.isupper():
            name = string.capwords(name.lower())
        kind = ((film.get("eventType") or {}).get("name") or "").lower()
        url = "%s/events/%s" % (base, film.get("urlName") or "")
        for show in film.get("showtimes") or []:
            stamp = (show.get("startDateTime") or "").lstrip("$D")
            if not stamp:
                continue
            zone = ZoneInfo((show.get("venue") or {}).get("timeZone") or source.get("zone", "America/Indiana/Indianapolis"))
            start = datetime.fromisoformat(stamp.replace("Z", "+00:00")).astimezone(zone).replace(tzinfo=None)
            if start.date() < today:
                continue
            event = {"venue": source["venue"], "title": name, "start": start, "url": url, "ticket_url": url,
                     "image": film.get("posterImageUrl") or film.get("imageUrl")}
            if kinds.get(kind):
                event["category"] = kinds[kind]
            events.append(event)
    return events


def ticketleap_listing(source, fetch, today):
    """An organization's TicketLeap listing (ticketleap.events/events/<org>): the page embeds its
    listings as JSON with event_start, listing_title, listing_slug and sold_out. Listings that run
    for more than a day (a weekly jam spanning the year) are left out. `months` more pages are read with ?month=YYYY-MM-01."""
    events, seen = [], set()
    month = today.replace(day=1)
    for n in range(source.get("months", 3)):
        url = source["url"] if n == 0 else "%s?month=%s" % (source["url"], month.strftime("%Y-%m-01"))
        page = fetch(url)
        at = page.find('[{"type":"listing"')
        month = (month + timedelta(days=32)).replace(day=1)
        if at < 0:
            continue
        items, _ = json.JSONDecoder().raw_decode(page, at)
        for item in items:
            if item.get("type") != "listing":
                continue
            start = datetime.strptime(item["event_start"], "%Y-%m-%d %H:%M:%S")
            end = datetime.strptime(item.get("event_end") or item["event_start"], "%Y-%m-%d %H:%M:%S")
            if end - start > timedelta(days=1):  # a standing series like a weekly jam
                continue
            if start.date() < today or (item.get("listing_id"), start) in seen:
                continue
            seen.add((item.get("listing_id"), start))
            link = "https://www.ticketleap.events/events/%s" % item.get("listing_slug", "")
            events.append({"venue": source["venue"], "title": clean_text(html.unescape(item.get("listing_title") or "")),
                           "start": start, "url": link, "ticket_url": link,
                           "image": urllib.parse.urljoin("https:", item["image"]) if item.get("image") else None,
                           "sold_out": bool(item.get("sold_out") or item.get("is_sold_out"))})
    return events


def wix_events_attr(source, fetch, today):
    """Wix sites that hand their event list to a custom element as an events-data attribute
    (Meyhouse Jazz): JSON with title, a UTC start, a venue key, image, url and ticketStatus.
    `rooms` maps each venue key to a venue id, or [id, venue info]; keys not listed are left out."""
    page = fetch(source["url"])
    found = re.search(r'events-data="([^"]+)"', page)
    if not found:
        raise ValueError("no events-data attribute found")
    zone = ZoneInfo(source.get("zone", "America/Los_Angeles"))
    base = re.match(r"https?://[^/]+", source["url"]).group(0)
    events = []
    for item in json.loads(html.unescape(found.group(1))):
        venue = source.get("rooms", {}).get(item.get("venue"))
        if not venue or (item.get("status") or "").upper() == "CANCELED":
            continue
        venue, info = venue if isinstance(venue, list) else (venue, None)
        start = datetime.fromisoformat(item["start"].replace("Z", "+00:00")).astimezone(zone).replace(tzinfo=None)
        if start.date() < today:
            continue
        url = urllib.parse.urljoin(base, item.get("url") or "")
        events.append({"venue": venue, "venue_info": info, "title": clean_text(item.get("title") or ""), "start": start,
                       "url": url, "ticket_url": url, "image": item.get("image"),
                       "sold_out": (item.get("ticketStatus") or "").lower() == "sold-out"})
    return events


def conrad_cards(source, fetch, today):
    """The Conrad Prebys Performing Arts Center (La Jolla Music Society): pages of event cards, each
    with a title, "Friday, December 18, 2026 &bull; 7:30 PM" (sometimes two times joined by "&amp;",
    or a date range with no time) and the hall. `rooms` maps a hall regex to a venue id, or [id, venue
    info]; other halls
    are left out. Reads `pages` pages (default 6) at /page/N/."""
    events, seen = [], set()
    for n in range(1, source.get("pages", 6) + 1):
        url = source["url"].rstrip("/") + ("/" if n == 1 else "/page/%d/" % n)
        try:
            page = fetch(url)
        except Exception:
            break
        cards = page.split('<div class="c-event-card">')[1:]
        if not cards:
            break
        for card in cards:
            card = re.sub(r"(?s)<svg.*?</svg>", "", card)
            link = re.search(r'c-event-card__link" href="([^"]+)"', card)
            title = re.search(r'c-event-card__title">(.*?)</h3>', card, re.S)
            when = re.search(r'c-event-card__date">(.*?)</time>', card, re.S)
            hall = re.search(r'c-event-card__venue">(.*?)More Info', card, re.S)
            if not (link and title and when and hall):
                continue
            hall = clean_text(re.sub(r"<[^>]+>", " ", hall.group(1)))
            venue = next((v for pattern, v in source["rooms"].items() if re.search(pattern, hall, re.I)), None)
            if not venue:
                continue
            venue, info = venue if isinstance(venue, list) else (venue, None)
            text = clean_text(html.unescape(re.sub(r"<[^>]+>", " ", when.group(1))))
            day = re.match(r"\w+, (\w+ \d+)(?:, (\d{4}))?", text)
            year = re.findall(r"\b(20\d\d)\b", text)
            if not (day and year):
                continue
            try:
                date_ = datetime.strptime("%s %s" % (day.group(1), day.group(2) or year[-1]), "%B %d %Y").date()
            except ValueError:
                continue
            if date_ < today:
                continue
            times = re.findall(r"\d{1,2}(?::\d\d)?\s*[AP]M", text.split("•", 1)[1] if "•" in text else "")
            image = re.search(r'\ssrc="(https://[^"?]+)', card)
            name = clean_text(html.unescape(re.sub(r"<[^>]+>", " ", title.group(1))))
            for clock in times or [None]:
                start = combine(date_, parse_clock(clock)) if clock else datetime.combine(date_, datetime.min.time())
                if (link.group(1), start) in seen:
                    continue
                seen.add((link.group(1), start))
                events.append({"venue": venue, "venue_info": info, "title": name, "start": start, "url": link.group(1),
                               "ticket_url": link.group(1), "image": image.group(1) if image else None,
                               "sold_out": "waitlist" in card.lower() or "sold out" in card.lower()})
    return events


def entry_meta_posts(source, fetch, today):
    """WordPress listings where each post is preceded by an entry-meta line of
    "<span class="arrow"> December 18, 2026 </span> | <span>7:30 PM</span>" (Wayward Music at the
    Chapel Performance Space), then an h2 entry-title link and a featured image."""
    events = []
    for block in fetch(source["url"]).split('<div class="entry-meta">')[1:]:
        day = re.search(r'class="arrow">\s*(\w+ \d{1,2}, \d{4})\s*</span>', block)
        clock = re.search(r"<span>\s*(\d{1,2}(?::\d\d)?\s*[AaPp]\.?[Mm]\.?)\s*</span>", block)
        title = re.search(r'<h2 class="entry-title"><a href="([^"]+)"[^>]*>(.*?)</a>', block, re.S)
        if not (day and title):
            continue
        try:
            date_ = datetime.strptime(day.group(1), "%B %d, %Y").date()
        except ValueError:
            continue
        if date_ < today:
            continue
        image = re.search(r'<img[^>]+src="([^"]+)"', block)
        events.append({"venue": source["venue"], "title": clean_text(html.unescape(re.sub(r"<[^>]+>", "", title.group(2)))),
                       "start": combine(date_, parse_clock(clock.group(1))) if clock else datetime.combine(date_, datetime.min.time()),
                       "url": title.group(1), "ticket_url": title.group(1), "image": image.group(1) if image else None})
    return events


def wp_block_events(source, fetch, today):
    """WordPress block-theme event lists (Museum of Making Music): each <li class="wp-block-post ...">
    has a date line ("Friday, December 18, 2026 7:00 PM" spread over spans), an h2 post-title link and
    a featured image, with a sold-out band. `classes` is a regex the li's classes must match."""
    events = []
    for item in fetch(source["url"]).split('<li class="wp-block-post ')[1:]:
        classes = item.split('"', 1)[0]
        if source.get("classes") and not re.search(source["classes"], classes):
            continue
        text = clean_text(re.sub(r'<span class="[^"]*date-short[^"]*">[^<]*</span>', "", item))
        text = clean_text(re.sub(r"<[^>]+>", " ", text))
        when = re.search(r"(\w+) (\d{1,2}), (\d{4}) (\d{1,2}:\d\d [AP]M)", text)
        title = re.search(r'<h2 class="wp-block-post-title[^"]*"><a href="([^"]+)"[^>]*>(.*?)</a>', item, re.S)
        if not (when and title):
            continue
        try:
            date_ = datetime.strptime("%s %s %s" % when.group(1, 2, 3), "%B %d %Y").date()
        except ValueError:
            continue
        if date_ < today:
            continue
        image = re.search(r'<img[^>]+src="([^"]+)"', item)
        events.append({"venue": source["venue"], "title": clean_text(html.unescape(title.group(2))),
                       "start": combine(date_, parse_clock(when.group(4))), "url": title.group(1),
                       "ticket_url": title.group(1), "image": image.group(1) if image else None,
                       "sold_out": "momm-sold-out-band" in item})
    return events


def restportal_events(source, fetch, today):
    """RestPortal event widgets (502 Bar): events-paginated.php returns a month of cards as JSONP,
    each with "12/18/26<br>Fri 9:00-12:00" and the act. Times without AM/PM are evening shows.
    Reads `months` months (default 2); `cmpid` is the widget's data-cmpid."""
    events, seen = [], set()
    for offset in range(source.get("months", 2)):
        reply = fetch("https://restportal.io/widgets/events-paginated.php?cmpID=%s&monthOffset=%d&callback=cb"
                      % (urllib.parse.quote(source["cmpid"]), offset))
        data = json.loads(reply[reply.find("(") + 1:reply.rfind(")")])
        page = data.get("html", "") if isinstance(data, dict) else data
        for card in page.split('rp-event-card">')[1:]:
            when = re.search(r"(\d{1,2})/(\d{1,2})/(\d{2})<br>\s*\w+\s+(\d{1,2})(?::(\d\d))?\s*([ap]m)?", card, re.I)
            name = re.search(r'<span class="music">(.*?)</span>', card, re.S)
            if not (when and name):
                continue
            month, day, year, hour, minute, half = when.groups()
            hour = int(hour) % 12 + (0 if (half or "").lower() == "am" else 12)
            start = datetime(2000 + int(year), int(month), int(day), hour % 24, int(minute or 0))
            title = clean_text(html.unescape(re.sub(r"<[^>]+>", " ", name.group(1))))
            if start.date() < today or (title, start) in seen:
                continue
            seen.add((title, start))
            image = re.search(r'<img src="([^"]+)"', card)
            events.append({"venue": source["venue"], "title": title, "start": start, "url": source["url"],
                           "ticket_url": None, "image": image.group(1) if image else None})
    return events


def data_sort_events(source, fetch, today):
    """Shopify event lists whose items carry data-sort="202612182000", data-title and data-url
    (Acoustic Music Works' in-store concerts)."""
    page = fetch(source["url"])
    base = re.match(r"https?://[^/]+", source["url"]).group(0)
    events = []
    for item in re.findall(r"<li [^>]*\sdata-event\s[^>]*>", page):
        stamp = re.search(r'data-sort="(\d{12})"', item)
        title = re.search(r'data-title="([^"]*)"', item)
        link = re.search(r'data-url="([^"]*)"', item)
        if not (stamp and title):
            continue
        start = datetime.strptime(stamp.group(1), "%Y%m%d%H%M")
        if start.date() < today:
            continue
        url = urllib.parse.urljoin(base, html.unescape(link.group(1))) if link else source["url"]
        events.append({"venue": source["venue"], "title": clean_text(html.unescape(title.group(1))), "start": start,
                       "url": url, "ticket_url": url})
    return events


def card_event_text(source, fetch, today):
    """WordPress card lists (Wonderlove): each card-event has an h5 date ("Friday, December 18th"),
    an h3 title, a details line with "9:00PM-2:00AM" and a tickets link."""
    events = []
    for card in fetch(source["url"]).split('<div class="card-event">')[1:]:
        day = re.search(r'<h5 class="date">\s*\w+,\s*(\w+ \d{1,2})(?:st|nd|rd|th)?', card)
        title = re.search(r"<h3[^>]*>(.*?)</h3>", card, re.S)
        if not (day and title):
            continue
        date_ = parse_month_day(day.group(1), today)
        if not date_ or date_ < today:
            continue
        text = clean_text(re.sub(r"<[^>]+>", " ", card))
        clock = re.search(r"(\d{1,2}(?::\d\d)?\s*[AP]M)\s*-", text, re.I)
        link = re.search(r'<a href="([^"]+)"[^>]*class="btn', card)
        image = re.search(r'<img[^>]+src="([^"]+)"', card)
        events.append({"venue": source["venue"], "title": clean_text(html.unescape(re.sub(r"<[^>]+>", "", title.group(1)))),
                       "start": combine(date_, parse_clock(clock.group(1))) if clock else datetime.combine(date_, datetime.min.time()),
                       "url": source["url"], "ticket_url": link.group(1) if link else None,
                       "image": image.group(1) if image else None})
    return events


def wix_gallery_shows(source, fetch, today):
    """Wix pro-gallery grids used as a show list (the Lamp Theatre): each item links to the show's
    page, with the title and a description of "Fri. Dec. 18\\n8 PM | $25"."""
    events = []
    for item in fetch(source["url"]).split('data-testid="gallery-item-item"')[1:]:
        link = re.search(r'gallery-item-click-action-link" href="([^"]+)"', item)
        title = re.search(r'gallery-item-title"[^>]*>(.*?)</div>', item, re.S)
        info = re.search(r'gallery-item-description"[^>]*>(.*?)</p>', item, re.S)
        if not (title and info):
            continue
        text = clean_text(html.unescape(re.sub(r"<[^>]+>|\\n", " ", info.group(1))))
        day = re.search(r"([A-Z][a-z]{2,8})\.? (\d{1,2})\b", re.sub(r"^\w+\.?\s+", "", text))
        if not day:
            continue
        date_ = parse_month_day("%s %s" % day.groups(), today)
        if not date_ or date_ < today:
            continue
        clock = re.search(r"\d{1,2}(?::\d\d)?\s*[AP]M", text, re.I)
        image = re.search(r'<img src="([^"]+)"', item)
        url = link.group(1) if link else source["url"]
        events.append({"venue": source["venue"], "title": clean_text(html.unescape(title.group(1))),
                       "start": combine(date_, parse_clock(clock.group(0))) if clock else datetime.combine(date_, datetime.min.time()),
                       "url": url, "ticket_url": url, "image": re.sub(r"/v1/fill/.*$", "", image.group(1)) if image else None})
    return events


def day_heading_lines(source, fetch, today):
    """A show list typed as paragraphs (the Kenton Club): a "Friday December 18" line, then the
    bill on the lines after it, acts joined with hyphens. Lines until the next day line make up
    the title; days whose text matches `skip` are dropped by scrape.py as usual."""
    lines = []
    for piece in re.split(r"<[^>]+>", fetch(source["url"])):
        line = clean_text(html.unescape(piece))
        if line and len(line) < 160 and not re.match(r"[{.@<]|var |window|function", line):
            lines.append(line)
    days = r"(?:mon|tues|wednes|thurs|fri|satur|sun)day"
    events, current = [], None
    for line in lines + ["Monday January 1"]:
        heading = re.match(days + r",?\s+([a-z]+\.? \d{1,2})$", line, re.I)
        if heading or (current and re.search(r"^(all shows|©|powered by)|@|booking|^\d+ [NSEW]\.? ", line, re.I)):
            if current and current[1]:
                events.append(current)
            current = None
            if heading:
                date_ = parse_month_day(heading.group(1), today)
                current = (date_, []) if date_ else None
            continue
        if current is not None and not re.match(r"featuring$", line, re.I):
            current[1].append(line)
    out = []
    for date_, parts in events:
        if date_ < today:
            continue
        title = ", ".join(parts[:source.get("max_lines", 3)])
        if source.get("hyphen_bill"):
            title = re.sub(r"\s*-\s*", ", ", title)
        title = re.sub(r"(\bpresents),", r"\1:", re.sub(r",\s*,", ",", title), flags=re.I).strip(" ,")
        out.append({"venue": source["venue"], "title": title, "start": datetime.combine(date_, datetime.min.time()),
                    "url": source["url"], "ticket_url": None})
    return out


def event_type_cards(source, fetch, today):
    """Hand-built card lists (Bynx): each <article class="event-card"> has data-event-date, an h3
    title, an event-type line ("Live Music", "Open Mic") and "8 PM – 11 PM". `types` is
    [[type regex, category], ...]; cards whose type matches none (brunch, games, open mics) are left out."""
    events = []
    for card in re.split(r'<article\s+class="event-card"', fetch(source["url"]))[1:]:
        day = re.search(r'data-event-date="(\d{4}-\d\d-\d\d)"', card)
        title = re.search(r"<h3[^>]*>(.*?)</h3>", card, re.S)
        kind = re.search(r'class="event-type"[^>]*>(.*?)<', card, re.S)
        if not (day and title and kind):
            continue
        date_ = datetime.strptime(day.group(1), "%Y-%m-%d").date()
        if date_ < today:
            continue
        kind = clean_text(html.unescape(kind.group(1)))
        category = next((c for pattern, c in source["types"] if re.search(pattern, kind, re.I)), None)
        if not category:
            continue
        clock = re.search(r'class="event-time"[^>]*>\s*(\d{1,2}(?::\d\d)?\s*[AP]M)', card, re.I)
        image = re.search(r"background-image:\s*url\('([^']+)'\)", card)
        events.append({"venue": source["venue"], "title": clean_text(html.unescape(re.sub(r"<[^>]+>", "", title.group(1)))),
                       "category": category,
                       "start": combine(date_, parse_clock(clock.group(1))) if clock else datetime.combine(date_, datetime.min.time()),
                       "url": source["url"], "image": image.group(1) if image else None})
    return events


def sugar_month_grid(source, fetch, today):
    """Sugar Calendar's month-grid block (The Cave's /full-calendar/): each event cell has
    data-eventurl, data-allday, a <time datetime="2026-12-18T21:00:00-0500"> and an
    event-cell__title. Multi-day bars repeat in every day they cross, so cells are kept once."""
    page = fetch(source["url"])
    events, seen = [], set()
    for match in re.finditer(r'data-eventurl="([^"]+)"', page):
        cell = page[match.end():match.end() + 3000]
        when = re.search(r'datetime="(\d{4}-\d{2}-\d{2}T\d{2}:\d{2})', cell)
        title = re.search(r'event-cell__title">(.*?)</div>', cell, re.S)
        if not (when and title) or (match.group(1), when.group(1)) in seen:
            continue
        seen.add((match.group(1), when.group(1)))
        start = datetime.strptime(when.group(1), "%Y-%m-%dT%H:%M")
        if re.search(r'data-allday="1"', cell[:400]):
            start = start.replace(hour=0, minute=0)
        if start.date() < today:
            continue
        events.append({"venue": source["venue"], "title": clean_text(html.unescape(title.group(1))),
                       "start": start, "url": match.group(1)})
    return events


def carbonhouse_cards(source, fetch, today):
    """Carbonhouse venue pages that print each run's next date on its card (the Kentucky Center's
    /events/venue/<hall>): "Thursday | January 14, 2027 | 7:00 PM". Cancelled runs say so in place
    of the date and are left out. Only the first page of cards is served without scripts."""
    events = []
    for card in fetch(source["url"]).split('class="eventItem')[1:]:
        title = re.search(r'<h3[^>]*>\s*<a href="([^"]+)"[^>]*>(.*?)</a>', card, re.S)
        when = re.search(r"(January|February|March|April|May|June|July|August|September|October|November|December)\s+(\d{1,2}),\s*(\d{4})", card)
        if not (title and when):
            continue
        date_ = datetime.strptime(" ".join(when.groups()), "%B %d %Y").date()
        if date_ < today:
            continue
        clock = re.search(r"\d{1,2}:\d{2}\s*[AP]M", card[when.end():when.end() + 200])
        image = re.search(r'<img src="([^"]+)"', card)
        events.append({"venue": source["venue"], "title": clean_text(html.unescape(re.sub(r"<[^>]+>", "", title.group(2)))),
                       "start": combine(date_, parse_clock(clock.group(0))) if clock else datetime.combine(date_, datetime.min.time()),
                       "url": title.group(1), "image": image.group(1) if image else None})
    return events


def elevent_buttons(source, fetch, today):
    """Cinemas whose WordPress film pages carry Elevent ticket buttons (Rodeo Cinema): the
    listing links each film's page (`link`), and each showtime is an
    <elevent-ticket-button-widget data-end='YYYY-MM-DD'> holding "<button>7:00 PM". The film's
    name is the page's h1.movie-name. Fetches pause a second apiece."""
    page = fetch(source["url"])
    links = list(dict.fromkeys(urllib.parse.urljoin(source["url"], link)
                               for link in re.findall(r'href="(%s)"' % source["link"], page)))[:source.get("limit", 40)]
    events, seen = [], set()
    for number, url in enumerate(links):
        if number:
            time.sleep(source.get("delay", 1))
        try:
            detail = fetch(url)
        except Exception:
            continue
        name = re.search(r'class="movie-name"[^>]*>(.*?)</h1>', detail, re.S)
        if not name:
            continue
        title = clean_text(html.unescape(re.sub(r"<[^>]+>", "", name.group(1))))
        for day, clock in re.findall(r"<elevent-ticket-button-widget data-end='(\d{4}-\d{2}-\d{2})'[^>]*>\s*<button>\s*(\d{1,2}:\d{2}\s*[AP]M)", detail, re.I):
            start = combine(datetime.strptime(day, "%Y-%m-%d").date(), parse_clock(clock))
            if start.date() < today or (title, start) in seen:
                continue
            seen.add((title, start))
            events.append({"venue": source["venue"], "title": title, "start": start, "url": url})
    return events


def bricks_calendar(source, fetch, today):
    """WordPress Bricks calendars (Shadowbox Live's /calendar/) that keep every showtime in a
    <script class="x-calendar-config"> JSON block: title "Show — Sat, Dec 19 · 7:00 pm", start in
    local time, url to the ticket page. The date suffix is dropped from the title."""
    match = re.search(r'class="x-calendar-config">(.*?)</script>', fetch(source["url"]), re.S)
    if not match:
        raise ValueError("no x-calendar-config on the page")
    events = []
    for item in json.loads(match.group(1)).get("events", []):
        start = datetime.strptime(item["start"][:16], "%Y-%m-%dT%H:%M")
        if start.date() < today:
            continue
        title = re.sub(r"\s+—\s+\w{3}, \w{3} \d{1,2}\s*·.*$", "", html.unescape(item.get("title") or ""))
        events.append({"venue": source["venue"], "title": clean_text(title), "start": start, "url": item.get("url")})
    return events


def webflow_show_pages(source, fetch, today):
    """Webflow show lists whose cards give only a date (The Jazz Kitchen's calendar site): each
    show's own page names its sets ("5p Show | Doors at 4p", "7:30p Show"). Shows with no set
    times listed keep the date alone, which the app shows as time TBA."""
    page = fetch(source["url"])
    skip = re.compile(source["skip"], re.I) if source.get("skip") else None
    events, seen = [], set()
    for card in page.split(source["card"])[1:]:
        link = re.search(r'href="(%s)"' % source["link"], card)
        name = re.search(r'<h3[^>]*>(.*?)</h3>', card, re.S)
        day = re.search(r'cal-start-date">([^<]+)<', card)
        if not (link and name and day):
            continue
        url = urllib.parse.urljoin(source["url"], link.group(1))
        title = clean_text(html.unescape(re.sub(r"<[^>]+>", "", name.group(1))))
        try:
            when = datetime.strptime(clean_text(day.group(1)), "%B %d, %Y").date()
        except ValueError:
            continue
        if url in seen or when < today or (skip and skip.search(title)):
            continue
        seen.add(url)
        if len(seen) > source.get("limit", 80):
            break
        time.sleep(source.get("delay", 1))
        try:
            detail = fetch(url)
        except Exception:
            continue
        image = re.search(r'<meta property="og:image" content="([^"]+)"', detail)
        text = clean_text(re.sub(r"<[^>]+>", " ", detail.split("confirm-description", 1)[-1][:6000]))
        clocks = re.findall(r"\b(\d{1,2}(?::\d{2})?)\s*([ap])\.?m?\.?\s+show\b", text, re.I)
        for clock in dict.fromkeys(clocks) or [None]:
            start = combine(when, parse_clock("%s%sm" % clock) if clock else None)
            events.append({"venue": source["venue"], "title": title, "start": start, "url": url,
                           "ticket_url": url, "image": image.group(1) if image else None})
    return events


def calendar_button_pages(source, fetch, today):
    """Cinemas whose film pages give each showtime as an <add-to-calendar> element with the
    film, hall, hall address and UTC start (Milwaukee Film's Oriental, Downer and Times).
    `venue_map` {pattern: id or [id, info]} folds a cinema's screens ("Downer Theatre - South Cinema") into one venue."""
    page = fetch(source["url"])
    links = list(dict.fromkeys(urllib.parse.urljoin(source["url"], link)
                               for link in re.findall(r'href="(%s)"' % source["link"], page)))[:source.get("limit", 60)]
    skip = re.compile(source["skip"], re.I) if source.get("skip") else None
    events, seen = [], set()
    for number, url in enumerate(links):
        if number:
            time.sleep(source.get("delay", 1))
        try:
            detail = fetch(url)
        except Exception:
            continue
        image = re.search(r'<meta property="og:image" content="([^"]+)"', detail)
        for tag in re.findall(r"<add-to-calendar\b([^>]*)>", detail):
            attrs = {k: html.unescape(v) for k, v in re.findall(r'([\w-]+)="([^"]*)"', tag)}
            if not attrs.get("start-time") or not attrs.get("film-name"):
                continue
            start = datetime.fromisoformat(attrs["start-time"].replace("Z", "+00:00"))
            title = clean_text(attrs["film-name"])
            hall = clean_text(attrs.get("venue")) or ""
            if start.date() < today - timedelta(days=1) or (title, start) in seen or (skip and skip.search(title)):
                continue
            seen.add((title, start))
            place = next((v for pattern, v in (source.get("venue_map") or {}).items() if re.search(pattern, hall, re.I)), slugify(hall))
            venue, info = place if isinstance(place, list) else (place, None)
            address = clean_text(re.sub(r"\s*\n\s*", ", ", attrs.get("venue-address") or "")) or None
            events.append({"venue": venue, "venue_info": info or {"name": hall, "address": address},
                           "title": title, "start": start, "url": url, "ticket_url": url,
                           "image": image.group(1) if image else None})
    return events


def ticket_date_pages(source, fetch, today):
    """Cinemas whose film pages list each showtime as a "ticket-date" line ("Sat, March 13, 2027
    11:00 AM"), linked from the home page (Enzian). The film's title is the page's <h1>."""
    page = fetch(source["url"])
    links = list(dict.fromkeys(urllib.parse.urljoin(source["url"], link)
                               for link in re.findall(r'href="(%s)"' % source["link"], page)))[:source.get("limit", 60)]
    events = []
    for number, url in enumerate(links):
        if number:
            time.sleep(source.get("delay", 1))
        try:
            detail = fetch(url)
        except Exception:
            continue
        name = re.search(r"<h1[^>]*>(.*?)</h1>", detail, re.S)
        if not name:
            continue
        title = clean_text(html.unescape(re.sub(r"<[^>]+>", "", name.group(1))))
        image = re.search(r'<meta property="og:image" content="([^"]+)"', detail)
        for stamp in dict.fromkeys(re.findall(r'class="ticket-date">([^<]+)<', detail)):
            try:
                start = datetime.strptime(clean_text(stamp), "%a, %B %d, %Y %I:%M %p")
            except ValueError:
                continue
            if start.date() >= today:
                events.append({"venue": source["venue"], "title": title, "start": start, "url": url,
                               "ticket_url": url, "image": image.group(1) if image else None})
    return events


def film_listing_pages(source, fetch, today):
    """Cinemas whose film pages group showtimes under day headings: <li class="film-listings__day">
    with "Saturday Dec 19" in an <h4>, then each time as a ticket link (the Belcourt). Film pages
    are linked from `url`; the title is the page's <h1>."""
    page = fetch(source["url"])
    links = list(dict.fromkeys(urllib.parse.urljoin(source["url"], link)
                               for link in re.findall(r'href="(%s)"' % source["link"], page)))[:source.get("limit", 60)]
    events = []
    for number, url in enumerate(links):
        if number:
            time.sleep(source.get("delay", 1))
        try:
            detail = fetch(url)
        except Exception:
            continue
        name = re.search(r"<h1[^>]*>(.*?)</h1>", detail, re.S)
        if not name:
            continue
        title = clean_text(html.unescape(re.sub(r"<[^>]+>", " ", name.group(1))))
        image = re.search(r'<meta property="og:image" content="([^"]+)"', detail)
        for day_block in detail.split('class="film-listings__day"')[1:]:
            heading = re.search(r"<h4[^>]*>(.*?)</h4>", day_block, re.S)
            day = parse_month_day(clean_text(heading.group(1)), today) if heading else None
            if not day or day < today:
                continue
            for link, clock in re.findall(r'film-listings__showing"><a href="([^"]+)"[^>]*>([^<]+)<', day_block):
                events.append({"venue": source["venue"], "title": title, "start": combine(day, parse_clock(clock)),
                               "url": url, "ticket_url": html.unescape(link), "image": image.group(1) if image else None})
    return events


def calendar_popup_pages(source, fetch, today):
    """Theaters whose show pages carry a month calendar with a hidden popup per day: "shows-date"
    ("Wednesday, December 02, 2026"), then each "show-entry" with its title and times (Cygnet).
    Show pages are linked from `url`; a show listed on several pages is kept once."""
    page = fetch(source["url"])
    links = list(dict.fromkeys(re.findall(r'href="(%s)"' % source["link"], page)))[:source.get("limit", 30)]
    skip = re.compile(source["skip"], re.I) if source.get("skip") else None
    events, seen = [], set()
    for number, url in enumerate(links):
        if number:
            time.sleep(source.get("delay", 1))
        try:
            detail = fetch(url)
        except Exception:
            continue
        for block in detail.split('class="shows-date">')[1:]:
            try:
                day = datetime.strptime(clean_text(block.split("<", 1)[0]), "%A, %B %d, %Y").date()
            except ValueError:
                continue
            if day < today:
                continue
            for entry in block.split('class="show-entry"')[1:]:
                name = re.search(r'class="show-title">\s*<a href="([^"]+)"[^>]*>(.*?)</a>', entry, re.S)
                if not name:
                    continue
                title = clean_text(html.unescape(re.sub(r"<[^>]+>", "", name.group(2))))
                if skip and skip.search(title):
                    continue
                for ticket, clock in re.findall(r"class=\"time\"><a[^>]*href='([^']*)'[^>]*>([^<]+)<", entry):
                    start = combine(day, parse_clock(clock))
                    if (title, start) in seen:
                        continue
                    seen.add((title, start))
                    events.append({"venue": source["venue"], "title": title, "start": start,
                                   "url": name.group(1), "ticket_url": ticket or name.group(1)})
    return events


def siff_day_grid(source, fetch, today):
    """SIFF's calendar shows one day per page (`url` takes the date via %s as YYYY-MM-DD). Each
    screening is a <div class="event ... <cinema name> <id> ..."> with a title and "12:00 pm / 150
    minutes"; `cinemas` maps a cinema-name pattern to a venue id, `venue_info` venue ids to details."""
    events = []
    for offset in range(source.get("days", 14)):
        day = today + timedelta(days=offset)
        if offset:
            time.sleep(source.get("delay", 1))
        try:
            page = fetch(source["url"] % day.isoformat())
        except Exception:
            continue
        links = dict(re.findall(r'id="(modal-film-[^"]+)".*?<h2>\s*<a href="([^"]+)"', page, re.S))
        for classes, modal, name, clock in re.findall(
                r'<div class="event ([^"]*)"[^>]*>\s*<a[^>]*href="#(modal-film-[^"]+)"[^>]*>\s*'
                r'<span class="title">(.*?)</span>\s*<span class="time">([^<]+)</span>', page):
            venue = next((v for pattern, v in source["cinemas"].items() if re.search(pattern, classes, re.I)), None)
            if not venue:
                continue
            url = urllib.parse.urljoin(source["url"], links.get(modal, "/calendar"))
            events.append({"venue": venue, "title": clean_text(html.unescape(name)),
                           "start": combine(day, parse_clock(clock.split("/")[0])), "url": url, "ticket_url": url,
                           "venue_info": (source.get("venue_info") or {}).get(venue)})
    return events


def film_month_grid(source, fetch, today):
    """Cinemas whose calendar is a month grid of days ("Tuesday, December 1, 2026") holding each
    film's title and times ("3:30pm/7pm") (the Grand Illusion). Reads this month and the next
    `months` via `url` + "?month=YYYY-MM"."""
    events, first = [], today.replace(day=1)
    for number in range(source.get("months", 2)):
        month = (first.replace(day=28) + timedelta(days=4)).replace(day=1) if number else first
        if number:
            first = month
            time.sleep(source.get("delay", 1))
        try:
            page = fetch(source["url"] + "?month=" + month.strftime("%Y-%m"))
        except Exception:
            if not number:
                raise  # this month's page failed: report why instead of "no events found"
            continue
        for block in page.split('date-display--day__full">')[1:]:
            try:
                day = datetime.strptime(clean_text(block.split("<", 1)[0]), "%A, %B %d, %Y").date()
            except ValueError:
                continue
            if day < today:
                continue
            block = block.split("</li>", 1)[0]
            for name, clocks in re.findall(r'class="film-title">(.*?)</span>\s*<div class="film-times">([^<]*)<', block, re.S):
                for clock in re.split(r"\s*[/,]\s*", clocks.strip()):
                    if clock:
                        events.append({"venue": source["venue"], "title": clean_text(html.unescape(name)),
                                       "start": combine(day, parse_clock(clock)), "url": source["url"]})
    return events


def feed_show_blocks(source, fetch, today):
    """Cinemas listing each film as a <div class="feed-show"> with its title in an <h2> link and
    each showing as "sat. dec, 19" plus a ticket link holding "1:15 PM" (Coral Gables Art Cinema)."""
    events = []
    for block in fetch(source["url"]).split('class="feed-show')[1:]:
        name = re.search(r'<h2><a href="([^"]+)">(.*?)</a></h2>', block, re.S)
        if not name:
            continue
        title = clean_text(html.unescape(re.sub(r"<[^>]+>", "", name.group(2))))
        image = re.search(r'<img[^>]+src="([^"]+)"', block)
        for date_text, ticket, clock in re.findall(
                r'class="cust-date">([^<]+)</span>\s*<span class="cust-time">\s*<a href="([^"]+)">([^<]+)<', block):
            day = parse_month_day(date_text, today)
            if not day or day < today:
                continue
            events.append({"venue": source["venue"], "title": title, "start": combine(day, parse_clock(clock)),
                           "url": name.group(1), "ticket_url": html.unescape(ticket),
                           "image": image.group(1) if image else None})
    return events


def gcal_link_calendar(source, fetch, today):
    """Month calendars whose shows each carry an add-to-Google-Calendar link holding the title, the
    start ("dates=20261129T200000/...", local time) and the show page in sprop (the Green Mill,
    WordPress Events Manager). Reads this month and the next `months - 1` via "?mo=M&yr=YYYY"."""
    events, seen, month = [], set(), today.replace(day=1)
    for number in range(source.get("months", 2)):
        if number:
            month = (month.replace(day=28) + timedelta(days=4)).replace(day=1)
            time.sleep(source.get("delay", 1))
        try:
            page = html.unescape(fetch("%s?mo=%d&yr=%d" % (source["url"], month.month, month.year)))
        except Exception:
            continue
        for query in re.findall(r'google\.com/calendar/event\?action=TEMPLATE&([^"\']+)', page):
            fields = urllib.parse.parse_qs(query)
            dates = (fields.get("dates") or [""])[0]
            try:
                start = datetime.strptime(dates.split("/")[0][:15], "%Y%m%dT%H%M%S")
            except ValueError:
                continue
            text = clean_text((fields.get("text") or [""])[0])
            # Late sets ("(1am - 4am) ...") are stamped 23:59 on the evening before.
            early = re.match(r"\(?\s*(\d{1,2})(?::(\d\d))?\s*am\b", text, re.I)
            if start.hour == 23 and start.minute == 59:
                # With no time in the title it is an after-midnight start: midnight, which reads as TBA.
                hour = int(early.group(1)) % 12 if early else 0
                start = datetime.combine(start.date() + timedelta(days=1), datetime.min.time()).replace(
                    hour=hour if hour < 6 else 0, minute=int(early.group(2) or 0) if early and hour < 6 else 0)
            title = clean_text(re.sub(r"^\(?[^()]{0,30}\)\s*", "", text))
            if source.get("skip") and re.search(source["skip"], title, re.I):
                continue
            url = next((p for p in fields.get("sprop", []) if p.startswith("http")), source["url"])
            if start.date() < today or (title, start) in seen:
                continue
            seen.add((title, start))
            events.append({"venue": source["venue"], "title": title, "start": start, "url": url})
    return events


def performance_lines(source, fetch, today):
    """Theaters whose show pages spell out every performance. `link` is the regex for show pages on
    the listing at `url` (and `more_urls`); `pattern` finds a performance's date and time in the page's
    text, by default Trustus's "Friday, January 15th – 7:30pm" (Geva, Carolina Theatre and Wortham differ)."""
    pattern = source.get("pattern", r"day,? ([A-Z][a-z]+ \d{1,2}(?:st|nd|rd|th)?(?:, \d{4})?)\s*[-–—@]\s*(\d{1,2}(?::\d{2})?\s*[ap]m)")
    links = {}
    for listing in [source["url"]] + source.get("more_urls", []):
        links.update(dict.fromkeys(re.findall(r'href="(%s)"' % source["link"], fetch(listing))))
    events = []
    for number, url in enumerate(list(links)[:source.get("limit", 20)]):
        if number:
            time.sleep(1)
        try:
            page = fetch(url)
        except Exception:
            continue
        title = next((clean_text(html.unescape(item.get("name") or "")) for item in json_ld_events(page)), None)
        named = re.search(r'<meta property="og:title" content="([^"]+)"', page)
        if not title and named:
            title = re.split(r" [-–|] (?=[^-–|]*$)", clean_text(html.unescape(named.group(1))))[0]  # drops the site's name
        image = re.search(r'<meta property="og:image" content="([^"]+)"', page)
        body = re.sub(r"<(script|style)\b.*?</\1>", " ", page, flags=re.S)
        text = clean_text(html.unescape(re.sub(r"<[^>]+>", " ", body)))
        for day_text, clock in dict.fromkeys(re.findall(pattern, text, re.I)):
            day = parse_month_day(day_text, today)
            if title and day and day >= today:
                events.append({"venue": source["venue"], "title": title, "start": combine(day, parse_clock(clock)),
                               "url": url, "image": image.group(1) if image else None})
    return events


def koger_calendar(source, fetch, today):
    """Koger Center: a month grid per page (?cal_month=1&cal_year=2027), each show named with its time."""
    events = []
    for ahead in range(source.get("months", 6)):
        month = (today.replace(day=1) + timedelta(days=31 * ahead + 1)).replace(day=1)
        if ahead:
            time.sleep(1)
        page = fetch("%s?cal_month=%d&cal_year=%d" % (source["url"], month.month, month.year))
        for label, cell in re.findall(r'<div class="calendar__day"\s+aria-description="[A-Za-z]+, ([A-Za-z]+ \d+)">(.*?)(?=<div class="calendar__day[ "]|$)', page, re.S):
            day = datetime.strptime("%s %d" % (label, month.year), "%B %d %Y").date()
            for link, title, clock in re.findall(r'href="([^"]+)">([^<]+)<span>([^<]*)</span>', cell):
                if day >= today:
                    events.append({"venue": source["venue"], "title": clean_text(html.unescape(title)),
                                   "start": combine(day, parse_clock(clock)), "url": link})
    return events


WEEKDAYS = {"mon": 0, "tue": 1, "wed": 2, "thu": 3, "fri": 4, "sat": 5, "sun": 6}


def weekly_showtimes(first, last, text):
    """Every performance from `first` to `last` for a pattern like "Thur.-Sat. 7:30 pm, Sun 3pm"."""
    shows = []
    name = r"(mon|tue|wed|thu|fri|sat|sun)[a-z]*\.?"
    for start, end, clock in re.findall(name + r"(?:\s*[-–]\s*" + name + r")?\s*(?:at\s*)?(\d{1,2}(?::\d{2})?\s*[ap]m)", text, re.I):
        low, high = WEEKDAYS[start.lower()], WEEKDAYS[(end or start).lower()]
        day = first
        while day <= last:
            if low <= day.weekday() <= high:
                shows.append(combine(day, parse_clock(clock)))
            day += timedelta(days=1)
    return sorted(set(shows))


def centre_stage(source, fetch, today):
    """Centre Stage (Greenville): each show's page gives its run ("January 14-17, 2027") and its
    weekly showtimes ("Thur. -Sat. 7:30 pm, Sun 3pm"). A show without both is left out."""
    links = dict.fromkeys(re.findall(r'<h2[^>]*><a href="(https://centrestage\.org/events/[a-z0-9-]+/)"', fetch(source["url"])))
    events = []
    for number, url in enumerate(list(links)[:source.get("limit", 15)]):
        if number:
            time.sleep(1)
        try:
            page = fetch(url)
        except Exception:
            continue
        title = re.search(r'<meta property="og:title" content="([^"]+)"', page)
        image = re.search(r'<meta property="og:image" content="([^"]+)"', page)
        text = clean_text(html.unescape(re.sub(r"<[^>]+>", " ", page)))
        run = re.search(r"Dates ([A-Z][a-z]+) (\d{1,2})(?:\s*[-–]\s*([A-Z][a-z]+ )?(\d{1,2}))?, (\d{4}) Showtimes (.{0,80}?) Running", text)
        if not (title and run):
            continue
        first = parse_month_day("%s %s, %s" % (run.group(1), run.group(2), run.group(5)), today)
        last = parse_month_day("%s %s, %s" % (run.group(3) or run.group(1), run.group(4) or run.group(2), run.group(5)), today)
        if not (first and last):
            continue
        times = weekly_showtimes(first, last, run.group(6))
        if not times and first == last and parse_clock(run.group(6)):
            times = [combine(first, parse_clock(run.group(6)))]
        for start in times:
            if start.date() >= today:
                events.append({"venue": source["venue"], "title": re.split(r" [-–|] ", clean_text(html.unescape(title.group(1))))[0],
                               "start": start, "url": url, "image": image.group(1) if image else None})
    return events


def opendate_site(source, fetch, today):
    """Lulu's Downtown, a Webflow site fed by Opendate: the list names each show's page, which
    gives "January 16, 2027 • 8:00 pm"."""
    base = re.match(r"https?://[^/]+", source["url"]).group(0)
    events = []
    for number, path in enumerate(list(dict.fromkeys(re.findall(r'href="(/shows/[^"]+)"', fetch(source["url"]))))[:source.get("limit", 40)]):
        if number:
            time.sleep(1)
        try:
            page = fetch(base + path)
        except Exception:
            continue
        title = re.search(r"<h1[^>]*>(.*?)</h1>", page, re.S) or re.search(r'<meta (?:property="og:title" content|content)="([^"]+)"', page)
        image = re.search(r'<meta (?:content="([^"]+)" property="og:image"|property="og:image" content="([^"]+)")', page)
        text = clean_text(html.unescape(re.sub(r"<[^>]+>", " ", page)))
        when = re.search(r"([A-Z][a-z]+ \d{1,2}, \d{4}) • (\d{1,2}:\d{2} [ap]m)", text)
        day = parse_month_day(when.group(1), today) if when else None
        if title and day and day >= today:
            events.append({"venue": source["venue"], "title": clean_text(html.unescape(re.sub(r"<[^>]+>", "", title.group(1)))),
                           "start": combine(day, parse_clock(when.group(2))), "url": base + path,
                           "image": (image.group(1) or image.group(2)) if image else None})
    return events


def regex_cards(source, fetch, today):
    """Show lists with one block of HTML per show, described by regexes in the source: `card` splits the
    page; `title`, `date`, `time`, `link` and `support` pick a card's parts (several groups are joined with
    a space); `only` keeps cards that match it. `rooms` [[pattern, id or [id, info]], ...] places a card,
    and once given, a card matching none is left out. `more_urls` are further pages, read `delay` seconds
    apart; pages that fail are skipped."""
    def part(name, card):
        match = re.search(source[name], card, re.S) if source.get(name) else None
        return clean_text(html.unescape(re.sub(r"<[^>]+>", " ", " ".join(g for g in (match.groups() or [match.group(0)]) if g)))) if match else ""

    events, seen = [], set()
    for number, url in enumerate([source["url"]] + source.get("more_urls", [])):
        if number:
            time.sleep(source.get("delay", 1))
        try:
            page = fetch(url)
        except Exception:
            if not number:
                raise
            continue
        for card in re.split(source["card"], page)[1:]:
            if source.get("only") and not re.search(source["only"], card, re.S):
                continue
            title, when = part("title", card), part("date", card)
            iso = re.search(r"(\d{4})-(\d\d)-(\d\d)", when)
            day = date(*map(int, iso.groups())) if iso else parse_month_day(re.sub(r"^(\d{1,2}) ([A-Za-z]{3,})", r"\2 \1", when), today)
            if not (title and day) or day < today:
                continue
            venue, info = source.get("venue"), None
            if source.get("rooms"):
                room = next((v for pattern, v in source["rooms"] if re.search(pattern, card, re.S)), None)
                if not room:
                    continue
                venue, info = room if isinstance(room, list) else (room, None)
            support, clock = part("support", card), parse_clock(part("time", card))
            start = combine(day, clock)
            if (title, start) in seen:
                continue
            seen.add((title, start))
            link = part("link", card)
            events.append({"venue": venue, "venue_info": info, "title": "%s with %s" % (title, support.strip(" ,")) if support else title,
                           "start": start, "url": urllib.parse.urljoin(source["url"], link) if link else source["url"]})
    return events


def va_rep_calendar(source, fetch, today):
    """Virginia Rep: a month grid per page ("?month=January+2027"), each day (its midnight as a Unix
    time) holding the shows on at each theater. `rooms` maps theater names to [id, info]."""
    events = []
    for ahead in range(source.get("months", 6)):
        month = (today.replace(day=1) + timedelta(days=31 * ahead + 1)).replace(day=1)
        if ahead:
            time.sleep(1)
        page = fetch(source["url"] + month.strftime("?month=%B+%Y"))
        for stamp, cell in re.findall(r"id='day-(\d+)'(.*?)(?=id='day-|$)", page, re.S):
            day = datetime.fromtimestamp(int(stamp), ZoneInfo(source["zone"])).date()
            if day < today or day.month != month.month:
                continue  # the grid repeats days of the months beside it
            for link, title, shows in re.findall(r'<li class="event [^>]*>\s*<a href="([^"]+)".*?class="event__title">(.*?)</p>(.*?)(?=<li class="event |$)', cell, re.S):
                for show in re.split(r'<li class="performance"', shows)[1:]:
                    clock = re.search(r"(\d{1,2}:\d{2}\s*[ap]m)", re.sub(r"<[^>]+>", "", show), re.I)
                    room = next((v for name, v in source["rooms"].items() if name in show), None)
                    if room and clock:
                        events.append({"venue": room[0], "venue_info": room[1], "title": clean_text(html.unescape(re.sub(r"<[^>]+>", "", title))),
                                       "start": combine(day, parse_clock(clock.group(1))), "url": link})
    return events
