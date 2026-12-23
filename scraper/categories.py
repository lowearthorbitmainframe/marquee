#!/usr/bin/env python3
"""Checks each show's category against every other listing of the same act, in every city.

    python3 categories.py            # correct data/<city>.json, write data/category-review.json
    python3 categories.py --dry-run  # only print what would change

Runs after scrape.py. A comedian at a mixed-use room is often filed as "other" or "music";
the same comedian's other dates show what the listing should say. Clear mismatches are
corrected, and the ones the listings don't settle go to data/category-review.json for a
person to decide. Decisions are kept in category_decisions.json, by artist key:

    {"pattonoswalt": "comedy", "somemagician": "varies"}

"varies" leaves each listing as its source has it and stops the question. "ask" also leaves
them alone, but keeps the act on the list until it's replaced with an answer.

A corrected show keeps its source's own category as "sourceCategory", and only those
original categories count as evidence, so a correction never backs itself up.
"""
import argparse
import json
import re
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

from scrape import NON_MUSIC_GENRES, NOT_CLUB_GENRES, load_json
from titles import CATEGORIES, CATEGORY_NAMES, artist_key
from venues import CITIES

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
REVIEW_PATH = DATA_DIR / "category-review.json"
DECISIONS_PATH = Path(__file__).resolve().parent / "category_decisions.json"

# A film or an exhibition can share its name with a play or a band, so those are left alone.
COMPARED = ("music", "comedy", "theater", "party", "other")
# Text around a name that differs between listings of the same act.
TITLE_EXTRAS = re.compile(
    r"\s*\([^)]*\)|\s*[-–|:]?\s*\bages:?\s*\d+.*$|\s*\|.*$|\s+(?:and|&)\s+friends$|"
    r"\s+-\s+(?:the\s+)?(?:musical|play|touring)$|^an evening with\s+", re.I)
# Names many unrelated listings share.
GENERIC = re.compile(
    r"^(closed.*|private(event|party|show).*|candlelight.*|special(guest|event)s?|tba|tbd|guests?|"
    r"(live)?music|comedy(show|night)?|openmic|showcase|houseparty|.*suites|"
    r"newyearseve.*|nye.*|.*holidays?|holiday(show|party)|christmas(eve|show|party)?|.*patricksday)$")
# "Bob Marley + Sublime Tribute Nite" and "Backstreet Boys vs. *Nsync Drag Brunch" are about an act, not by it.
ABOUT = re.compile(r"\btribute\b|\bvs\b|\brave\b", re.I)
# Ticketmaster files many concerts under arts and theater, so these stay music.
CONCERT = re.compile(r"\b(orchestra|symphony|philharmonic|sinfonia|sinfonietta|in concert)\b", re.I)
# A symphony's own concerts are music, wherever they're filed.
SYMPHONY = re.compile(r"\b(symphony|philharmonic|orchestra)\b(?! (?:hall|center|space|theat(?:er|re)))", re.I)
TITLE_PATTERNS = dict(CATEGORIES)
# Stage shows Ticketmaster leaves in "other" that may have nothing to compare with.
STAGE = re.compile(r"\b(ballets?|nutcracker|opera|musical|cirque|flamenco|dance (?:company|theat(?:er|re)))\b|\s-\s+play$", re.I)
# Which way to lean when the listings are split evenly.
LEANING = ("comedy", "theater", "party", "music")


def show_key(name):
    return artist_key(TITLE_EXTRAS.sub("", name or ""))


def original_category(event):
    return event.get("sourceCategory") or event["category"]


def is_default(event):
    """Whether the category is only a fallback. Venue calendars rarely say what a show is, so
    they come out as music (the room's usual fare, or titles.classify's last resort)."""
    category = original_category(event)
    ticketmaster = "ticketmaster" in (event.get("source") or "")
    return category == "other" or (category == "music" and not ticketmaster)


def is_one_word(name):
    """One plain word ("Heart", "Rocco") is often two different acts."""
    return len(re.sub(r"^the\s+", "", TITLE_EXTRAS.sub("", name or "").strip(), flags=re.I).split()) == 1


def act_keys(event):
    """The keys for the act a listing is about: its only artist, or the one its title opens
    with, or the title itself. Longer bills only count for the act that names the show."""
    title, artists = event["title"], event["artists"]
    keys = []
    if artists and not ABOUT.search(title):
        lead = artists[0]
        # "Love, Gibby" and "80s vs 90s" aren't acts called Love and 80s.
        names_show = re.match(r"(?:the\s+)?" + re.escape(re.sub(r"^the\s+", "", lead, flags=re.I))
                              + (r"\s*(?:$|[:(|]|[-–]\s)" if is_one_word(lead) else r"\b"), title, re.I)
        if names_show or (len(artists) == 1 and not is_one_word(lead)):
            keys.append(show_key(lead))
    keys.append(show_key(title))
    return [k for k in dict.fromkeys(keys) if len(k) > 2 and not GENERIC.match(k)]


def count_votes(events):
    """{act key: {category: rooms listing it that way}}. A long run at one theater is one vote."""
    votes = defaultdict(lambda: defaultdict(set))
    for event in events:
        category = original_category(event)
        if category in COMPARED and category != "other":
            for key in act_keys(event):
                votes[key][category].add((event["venueId"], is_default(event)))
    return votes


def judge(event, votes, decisions, records):
    """(verdict, category, key): "fix" to the category, "ask" a person (the category is the
    best guess, None without one), or "keep". `records` is data/artists.json."""
    current = original_category(event)
    if current not in COMPARED:
        return "keep", current, None
    keys = act_keys(event)
    for key in keys:
        if key in decisions:
            decided = decisions[key]
            if decided == "ask":
                return "ask", None, key
            return ("keep", current, key) if decided in ("varies", current) else ("fix", decided, key)
    lead = (event["artists"] or [""])[0]
    if current == "theater" and (SYMPHONY.search(event["title"]) or SYMPHONY.search(lead)) \
            and not STAGE.search(event["title"] + " " + lead):
        return "fix", "music", keys[0] if keys else None
    # A title that names its own category ("Emo Night Brooklyn") outranks the comparison.
    if current != "other" and current in TITLE_PATTERNS and TITLE_PATTERNS[current].search(event["title"]):
        return "keep", current, None
    key = next((k for k in keys if k in votes), None)
    if not key:
        if current != "other" or not keys or TITLE_PATTERNS["other"].search(event["title"]):
            return "keep", current, None
        # "Other" shows up under none of the app's filters, so an act with nothing to compare
        # is still a question, unless it's plainly a stage show.
        if STAGE.search(" ".join([event["title"]] + event["artists"])):
            return "fix", "theater", keys[0]
        return "ask", None, keys[0]

    name = (event["artists"] or [event["title"]])[0]
    one_word = is_one_word(name)
    genre = (records.get(key) or {}).get("genre")
    # Default categories only count when no listing says anything firmer.
    firm = {c: {v for v, default in rooms if not default} for c, rooms in votes[key].items()}
    firm = {c: rooms for c, rooms in firm.items() if rooms}
    if not firm and current == "other" and STAGE.search(" ".join([event["title"]] + event["artists"])):
        return "fix", "theater", key
    if not firm:
        # Only calendars that call everything music have it: a hint, not evidence.
        return ("ask" if current == "other" else "keep"), "music", key
    best = min(firm, key=lambda c: (-len(firm[c]), LEANING.index(c)))
    rooms, share = len(firm[best]), len(firm[best]) / sum(len(r) for r in firm.values())
    if best == current:
        return "keep", current, key

    if {best, current} == {"music", "party"}:
        # The app lists a named DJ under both, so this only moves club nights that a venue's
        # calendar calls music, and it's never worth a question.
        club = best == "party" and is_default(event) and genre not in NOT_CLUB_GENRES
        return ("fix" if club and rooms >= 4 and share >= 0.8 else "keep"), best, key
    if current == "music" and best == "theater" and (
            CONCERT.search(event["title"] + " " + " ".join(event["artists"])) or genre and genre not in NON_MUSIC_GENRES):
        return "keep", current, key

    if current == "other":
        clear = share == 1 and best in ("comedy", "theater") or rooms >= 3 and share >= 0.75
        clear = clear or event["venueId"] in firm[best] and share > 0.5
    elif is_default(event):
        # A musician can share a comedian's name, so one other listing isn't enough for them.
        musician = genre and genre not in NON_MUSIC_GENRES
        needed = 3 if one_word or musician else 2 if best == "theater" else 1
        clear = share >= 0.75 and rooms >= needed
    else:
        clear = rooms >= 5 and share >= 0.85
    if clear:
        return "fix", best, key
    if one_word and rooms < 2:
        return "keep", current, key
    return "ask", best, key


def check(feeds, decisions, records):
    """Corrects the feeds in place. Returns (changed feed ids, corrections, questions)."""
    votes = count_votes(e for feed in feeds.values() for e in feed["events"])
    changed, fixes, questions = set(), Counter(), {}
    for city, feed in feeds.items():
        venues = {v["id"]: v["name"] for v in feed["venues"]}
        for event in feed["events"]:
            verdict, category, key = judge(event, votes, decisions, records)
            source = original_category(event)
            wanted = category if verdict == "fix" else source
            if event["category"] != wanted:
                changed.add(city)
            event["category"] = wanted
            event.pop("sourceCategory", None)
            if wanted != source:
                event["sourceCategory"] = source
                fixes[(event["artists"] or [event["title"]])[0], source, wanted] += 1
            if verdict == "ask":
                question = questions.setdefault(key, {
                    "key": key, "name": (event["artists"] or [event["title"]])[0], "suggested": category,
                    "listedAs": {c: len(rooms) for c, rooms in sorted(votes.get(key, {}).items())}, "shows": []})
                question["shows"].append({
                    "city": feed["city"]["name"], "venue": venues.get(event["venueId"], event["venueId"]),
                    "title": event["title"], "start": event["start"], "category": source,
                    "url": event.get("url") or event.get("ticketUrl")})
    for question in questions.values():
        # A few examples are enough to decide on; a long run can have thousands of dates.
        question["count"] = len(question["shows"])
        question["shows"] = sorted(question["shows"], key=lambda s: s["start"])[:3]
    return changed, fixes, sorted(questions.values(), key=lambda q: (q["shows"][0]["start"], q["key"]))


def load_decisions():
    decisions = json.loads(DECISIONS_PATH.read_text())
    unknown = {k: v for k, v in decisions.items() if v not in CATEGORY_NAMES + ("varies", "ask")}
    if unknown:
        raise ValueError("unknown categories in %s: %s" % (DECISIONS_PATH.name, unknown))
    return decisions


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true", help="print the changes without saving them")
    options = parser.parse_args()
    paths = {c["id"]: DATA_DIR / (c["id"] + ".json") for c in CITIES}
    feeds = {city: json.loads(path.read_text()) for city, path in paths.items() if path.exists()}
    changed, fixes, questions = check(feeds, load_decisions(), load_json(DATA_DIR / "artists.json", {}))
    for (name, source, category), count in sorted(fixes.items(), key=lambda item: (-item[1], item[0])):
        print("%4d  %-7s -> %-7s  %s" % (count, source, category, name))
    print("%d shows by %d acts corrected; %d acts need a decision" % (sum(fixes.values()), len(fixes), len(questions)))
    if options.dry_run:
        return
    for city in changed:
        # Same layout as scrape.py writes.
        paths[city].write_text(json.dumps(feeds[city], ensure_ascii=False, separators=(",", ":")))
    review = {"generatedAt": datetime.now(timezone.utc).isoformat(timespec="seconds"),
              "corrected": sum(fixes.values()), "questions": questions}
    REVIEW_PATH.write_text(json.dumps(review, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
