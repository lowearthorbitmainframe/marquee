import json
import tempfile
import time
import unittest
from datetime import date, datetime
from pathlib import Path
from unittest import mock
from zoneinfo import ZoneInfo

import adapters
from adapters import image_url, parse_iso, parse_ticketmaster, slugify, ticketmaster_category
from links import apple_id, collect_links
from scrape import normalize, remove_duplicates
from titles import artist_key, classify, display_title, is_sold_out, parse_artists
from venues import CITIES, FOUND_VENUES


class ParseArtists(unittest.TestCase):
    def check(self, title, expected):
        self.assertEqual(parse_artists(title), expected, title)

    def test_real_titles(self):
        self.check("Francis of Delirium with Beatrix", ["Francis of Delirium", "Beatrix"])
        self.check("Qendresa - SOLD OUT", ["Qendresa"])
        self.check("sahn - ten thousand mistakes Tour", ["sahn"])
        self.check("The Hails - Duckpond Tour with Meldrop", ["The Hails", "Meldrop"])
        self.check("young friend with marinelli", ["young friend", "marinelli"])
        self.check("aeter - Haunting Hour", ["aeter"])
        self.check("Echoe Events Presents BabyBartier, Sir Untre", ["BabyBartier", "Sir Untre"])
        self.check("System Error: Gentlemens Club, Neumonic, Snuffy", ["System Error", "Gentlemens Club", "Neumonic", "Snuffy"])
        self.check(
            "Michale Graves, Sophia Mengrosso, Leave It To Cleaver",
            ["Michale Graves", "Sophia Mengrosso", "Leave It To Cleaver"],
        )

    def test_lineup_survives_tribute_act(self):
        self.check(
            "Fair Warning (Tribute to Van Halen), Colonel Angus (AC/DC Tribute), Past Due",
            ["Fair Warning", "Colonel Angus", "Past Due"],
        )
        self.check("Marilyn Manson: Live in Los Angeles", ["Marilyn Manson"])
        self.check("Cody Dickinson (of North Mississippi Allstars)", ["Cody Dickinson"])

    def test_slash_and_underscore_lineups(self):
        self.check("lozenge / Blimp / Hysteria57", ["lozenge", "Blimp", "Hysteria57"])
        self.check("TALEEN KALI _ SALINE _ NEOCONS", ["TALEEN KALI", "SALINE", "NEOCONS"])
        self.check("POPFREE / **tba special guest** / Blazed", ["POPFREE", "Blazed"])
        self.check("MINERVA HOYT / FRUIT LO0OPS (CHI) / SLEEVIES (SEA)", ["MINERVA HOYT", "FRUIT LO0OPS", "SLEEVIES"])
        self.check("AC/DC", ["AC/DC"])

    def test_plus_inside_band_names(self):
        self.check("Non Plus Temps, Pateka", ["Non Plus Temps", "Pateka"])

    def test_drops_connectors_and_placeholders(self):
        self.check("with Silverdeer", ["Silverdeer"])
        self.check("performed by Jimmy Rip", ["Jimmy Rip"])
        self.check("Thee Sacred Souls, Special Guest", ["Thee Sacred Souls"])
        self.check("Camp Flog Gnaw 2026", [])

    def test_fundraiser_text_is_not_an_artist(self):
        self.check("A Benefit for Mike Roche of TSOL - Please donate to the GoFundMe", [])

    def test_an_evening_with(self):
        self.check("An Evening With Faouzia", ["Faouzia"])

    def test_keeps_ampersand_band_names(self):
        self.check("Simon & Garfunkel", ["Simon & Garfunkel"])
        self.check("Mumford & Sons with Beatrix", ["Mumford & Sons", "Beatrix"])

    def test_role_suffix(self):
        self.check("Adron + Languid Machinations (DJ Set)", ["Adron", "Languid Machinations"])

    def test_event_titles_are_not_artists(self):
        self.assertEqual(parse_artists("Emo Night LA"), [])
        self.assertEqual(parse_artists("Electric Feels: Indie Rock + Electronic Dance Party"), [])


class Helpers(unittest.TestCase):
    def test_date_only_listing_has_no_made_up_time(self):
        zone = ZoneInfo("America/Los_Angeles")
        raw = {"venue": "greek-theatre", "title": "Damien Rice", "start": datetime(2027, 5, 25)}
        self.assertTrue(normalize(raw, zone)["timeTBA"])
        raw["start"] = datetime(2027, 5, 25, 20, 0)
        self.assertNotIn("timeTBA", normalize(raw, zone))

    def test_same_show_from_two_sources_is_kept_once(self):
        first = {"venueId": "1720", "start": "2026-11-07T20:00:00-08:00", "artists": ["Gutalax"], "title": "Gutalax", "source": "1720"}
        second = dict(first, title="GUTALAX with Friends", artists=["Gutalax", "Spasm"], source="dice.fm venues")
        other_day = dict(first, start="2026-11-08T20:00:00-08:00")
        self.assertEqual(remove_duplicates([first, second, other_day]), [first, other_day])

    def test_fill_only_source_skips_days_another_source_lists(self):
        ticketmaster = {"venueId": "tower", "start": "2027-03-14T19:00:00-05:00", "artists": ["Bethel Music"], "title": "Bethel Music", "source": "app.ticketmaster.com"}
        site = dict(ticketmaster, title="Bethel Music 2027 Tour", artists=["Bethel Music 2027 Tour"], source="tower")
        open_day = dict(site, start="2027-03-15T19:00:00-05:00")
        self.assertEqual(remove_duplicates([site, ticketmaster, open_day], {"tower"}), [ticketmaster, open_day])

    def test_early_and_late_shows_from_one_source_both_stay(self):
        early = {"venueId": "laugh-factory-hollywood", "start": "2026-11-06T19:30:00-08:00", "artists": ["Earthquake"], "title": "All-Star Comedy", "source": "laugh-factory-hollywood"}
        late = dict(early, start="2026-11-06T22:00:00-08:00")
        self.assertEqual(remove_duplicates([early, late]), [early, late])

    def test_venue_spellings_merge(self):
        self.assertEqual(slugify("The Roxy Theatre"), "the-roxy")
        self.assertEqual(slugify("The Mint "), "the-mint")
        self.assertEqual(slugify("The Novo by Microsoft"), "the-novo")
        self.assertEqual(slugify("Hollywood Pantages Theatre"), "pantages-theatre")

    def test_ticketmaster_event(self):
        item = {
            "name": "Beach House", "url": "https://tm.example/1",
            "dates": {"start": {"localDate": "2026-12-01", "localTime": "19:30:00"}, "status": {"code": "onsale"}},
            "images": [{"url": "small.jpg", "width": 100}, {"url": "big.jpg", "width": 1000}],
            "priceRanges": [{"min": 45.5}],
            "_embedded": {
                "venues": [{"name": "Hollywood Bowl", "city": {"name": "Los Angeles"}, "address": {"line1": "2301 N Highland Ave"}, "location": {"latitude": "34.11", "longitude": "-118.33"}}],
                "attractions": [{"name": "Beach House", "externalLinks": {
                    "homepage": [{"url": "https://beachhousebaltimore.com"}],
                    "instagram": [{"url": "https://instagram.com/beachhousebaltimore"}],
                }}, {"name": "Slow Pulp"}],
            },
        }
        event = parse_ticketmaster(item)
        self.assertEqual(event["venue"], "hollywood-bowl")
        self.assertEqual(event["artists"], ["Beach House", "Slow Pulp"])
        self.assertEqual(event["image"], "big.jpg")
        self.assertEqual(event["price"], "From $46")
        self.assertEqual(event["start"], datetime(2026, 12, 1, 19, 30))
        self.assertEqual(event["venue_info"]["lat"], 34.11)
        self.assertIsNone(parse_ticketmaster(dict(item, name="VIP Parking Pass")))
        self.assertEqual(event["artist_links"], {"Beach House": {
            "website": "https://beachhousebaltimore.com", "instagram": "https://instagram.com/beachhousebaltimore"}})

    def test_empty_lineup_is_not_guessed_from_title(self):
        zone = ZoneInfo("America/Los_Angeles")
        raw = {"venue": "walt-disney-concert-hall", "title": "Daniel Harding Leads Bernstein & Brahms",
               "start": datetime(2026, 11, 6, 20), "artists": []}
        self.assertEqual(normalize(raw, zone)["artists"], [])
        del raw["artists"]
        self.assertTrue(normalize(raw, zone)["artists"])

    def test_month_with_comma(self):
        from adapters import parse_month_day
        from datetime import date
        self.assertEqual(parse_month_day("Thu Nov, 5 2026", date(2026, 11, 1)), date(2026, 11, 5))

    def test_written_out_json_ld_date(self):
        self.assertEqual(parse_iso("Nov 05, 2026"), datetime(2026, 11, 5))
        self.assertIsNone(parse_iso("TBD"))

    def test_film_titles_are_not_artists(self):
        zone = ZoneInfo("America/Los_Angeles")
        raw = {"venue": "new-beverly-cinema", "title": "Double Harness / Peter Ibbetson",
               "start": datetime(2026, 11, 5, 19, 30), "category": "film"}
        event = normalize(raw, zone)
        self.assertEqual(event["category"], "film")
        self.assertEqual(event["artists"], [])

    def test_ticketmaster_categories(self):
        def item(segment, genre):
            return {"classifications": [{"segment": {"id": segment}, "genre": {"name": genre}}]}
        self.assertEqual(ticketmaster_category(item("KZFzniwnSyZfZ7v7nJ", "Rock")), "music")
        self.assertEqual(ticketmaster_category(item("KZFzniwnSyZfZ7v7na", "Comedy")), "comedy")
        self.assertEqual(ticketmaster_category(item("KZFzniwnSyZfZ7v7na", "Theatre")), "theater")
        self.assertEqual(ticketmaster_category(item("KZFzniwnSyZfZ7v7nn", "Drama")), "film")
        self.assertEqual(ticketmaster_category(item("KZFzniwnSyZfZ7v7nJ", "Dance/Electronic")), "party")

    def test_rave_titles_are_nightlife(self):
        self.assertEqual(classify("Basstripper: Dieselboy b2b Craze"), "party")
        self.assertEqual(classify("Carl Cox All Night Long"), "party")
        self.assertEqual(classify("Gilla Band"), "music")

    def test_links_from_musicbrainz_relations(self):
        relations = [
            {"type": "social network", "url": {"resource": "https://twitter.com/slowpulpband"}},
            {"type": "official homepage", "url": {"resource": "https://www.slowpulp.com/"}},
            {"type": "social network", "url": {"resource": "https://www.instagram.com/slowpulp/"}},
            {"type": "bandcamp", "url": {"resource": "https://slowpulp.bandcamp.com/"}},
        ]
        self.assertEqual(collect_links(relations), {
            "website": "https://www.slowpulp.com/",
            "instagram": "https://www.instagram.com/slowpulp/",
            "bandcamp": "https://slowpulp.bandcamp.com/",
        })
        self.assertEqual(apple_id("https://music.apple.com/us/artist/slow-pulp/1180495553?uo=4"), "1180495553")

    def test_image_shapes(self):
        self.assertEqual(image_url("a.jpg"), "a.jpg")
        self.assertEqual(image_url(["a.jpg", "b.jpg"]), "a.jpg")
        self.assertEqual(image_url({"@type": "ImageObject", "url": "a.jpg"}), "a.jpg")
        self.assertIsNone(image_url({}))

    def test_key_matches_variants(self):
        self.assertEqual(artist_key("The Beyoncé"), artist_key("beyonce"))
        self.assertEqual(artist_key("Simon & Garfunkel"), artist_key("simon and garfunkel"))

    def test_flags(self):
        self.assertTrue(is_sold_out("Qendresa - SOLD OUT"))
        self.assertEqual(display_title("Qendresa - SOLD OUT"), "Qendresa")
        self.assertEqual(display_title("Rachel Scanlon ( SOLD OUT )"), "Rachel Scanlon")
        self.assertEqual(display_title("The Earl (Sold Out)"), "The Earl")
        self.assertEqual(classify("Stand-Up Comedy Night"), "comedy")
        self.assertEqual(classify("Gilla Band"), "music")

    def test_ticketmaster_time_zones(self):
        def show(zone):
            return {"name": "Hapa", "dates": {"timezone": zone, "start": {"localDate": "2027-01-09", "localTime": "19:30:00"}},
                    "_embedded": {"venues": [{"name": "Blue Note Hawaii"}]}}
        self.assertIsNotNone(parse_ticketmaster(show("Pacific/Honolulu")))
        self.assertIsNotNone(parse_ticketmaster(show("America/Anchorage")))
        self.assertIsNone(parse_ticketmaster(show("Australia/Adelaide")))

    def test_fever_front_page_stands_in_for_a_missing_category(self):
        """A city without a stand-up page gets Fever's front page, whose concerts were filed as comedy."""
        front = '<title>Events in Mobile &amp; Things to do - Fever | Fever</title>' + "".join('data-plan-id="%d"' % n for n in (1, 2, 3))
        pages = {"candlelight": '<title>Candlelight</title>data-plan-id="1"', "stand-up": front, "theater-play": front}

        def fetch(url):
            return pages[url.rsplit("/", 1)[1]]

        def show(name):
            return {"name": name, "venue": "Hall", "sessions": ["2027-01-09T19:00:00"], "read": time.time()}
        with tempfile.NamedTemporaryFile("w", suffix=".json") as cache, \
                mock.patch.object(adapters, "FEVER_CACHE", cache.name), mock.patch.object(adapters.time, "sleep"):
            json.dump({"1": show("Candlelight: ABBA"), "2": show("Ghost Walking Tour"), "3": show("The Jury Experience")}, cache)
            cache.flush()
            events = adapters.fever_city({"city": "mobile"}, fetch, date(2027, 1, 1))
        self.assertEqual([(e["title"], e["category"]) for e in events],
                         [("Candlelight: ABBA", "music"), ("The Jury Experience", "theater")])

    def test_weekly_showtimes(self):
        """A run's weekday pattern becomes one show per matching day."""
        shows = adapters.weekly_showtimes(date(2027, 1, 14), date(2027, 1, 17), "Thur. -Sat. 7:30 pm, Sun 3pm")
        self.assertEqual([s.strftime("%m-%d %H:%M") for s in shows], ["01-14 19:30", "01-15 19:30", "01-16 19:30", "01-17 15:00"])

    def test_performance_lines(self):
        """Each date and time a show's page prints becomes a performance; the site's name is dropped."""
        pages = {"https://example.com/": '<a href="https://example.com/show/a/">A</a>',
                 "https://example.com/show/a/": '<meta property="og:title" content="A - B - The Site"/>Jan 13, 2027 <b>Wednesday, 07:30 PM</b>'}
        events = adapters.performance_lines({"url": "https://example.com/", "link": "https://example.com/show/[a-z]+/", "venue": "x",
                                             "pattern": r"([A-Z][a-z]{2} \d{1,2}, \d{4}) [A-Z][a-z]+day, (\d{2}:\d{2} [AP]M)"},
                                            pages.__getitem__, date(2027, 1, 1))
        self.assertEqual([(e["title"], str(e["start"])) for e in events], [("A - B", "2027-01-13 19:30:00")])

    def test_regex_cards(self):
        """Cards are read by the source's regexes; one in no wanted room is left out."""
        page = ('<article class="a"><h1>One</h1><time>Fri, Jan 15 AT 8 PM</time></article>'
                '<article class="b"><h1>Two</h1><time>Sat, Jan 16 AT 7:30 PM</time></article>')
        events = adapters.regex_cards({"url": "https://example.com/", "card": "<article", "title": "<h1>(.*?)</h1>",
                                       "date": "<time>([^<]+?) AT", "time": r"AT (\d[^<]*M)", "rooms": [['class="b"', "b"]]},
                                      lambda url: page, date(2027, 1, 1))
        self.assertEqual([(e["venue"], e["title"], str(e["start"])) for e in events], [("b", "Two", "2027-01-16 19:30:00")])

    def test_koger_calendar(self):
        page = ('<div class="calendar__day calendar__day--noevent"><div class="calendar__day__num">15</div></div>'
                '<div class="calendar__day"  aria-description="Saturday, January 16"><div class="calendar__day__num">16</div>'
                '<a name="x" href="https://example.com/a/">A<span>2:00 pm</span></a><a href="https://example.com/a/">A<span>7:30 pm</span></a></div>')
        events = adapters.koger_calendar({"url": "https://example.com/", "venue": "k", "months": 1}, lambda url: page, date(2027, 1, 1))
        self.assertEqual([str(e["start"]) for e in events], ["2027-01-16 14:00:00", "2027-01-16 19:30:00"])

    def test_capri_captions(self):
        """A run plays only on its listed weekdays; single dates are evening shows."""
        page = ('<div class="image-caption"><p>NAZA<br>January 8-11</p><p>FRI-SAT-SUN: 4:00 &amp; 7:00</p></div>'
                '<div class="image-caption"><p>VERTIGO<br>Wednesday, February 24 @ 6:30</p></div>')
        events = adapters.capri_captions({"url": "https://example.com/", "venue": "capri"}, lambda url: page, date(2026, 12, 24))
        self.assertEqual([e["start"].isoformat()[:16] for e in events],
                         ["2027-01-08T16:00", "2027-01-08T19:00", "2027-01-09T16:00", "2027-01-09T19:00",
                          "2027-01-10T16:00", "2027-01-10T19:00", "2027-02-24T18:30"])


class Cities(unittest.TestCase):
    def test_city_lists_agree(self):
        """Every city needs a unique id, a place in the picker, and a spot in the website's venue form."""
        site = Path(__file__).resolve().parent.parent / "site"
        form = (site / "public/venues.html").read_text(encoding="utf-8")
        submit = (site / "functions/api/submit.js").read_text(encoding="utf-8")
        ids = [c["id"] for c in CITIES if c.get("ready", True)]
        self.assertEqual(len(ids), len(set(ids)))
        for city in CITIES:
            ZoneInfo(city["timezone"])
            self.assertTrue(city.get("area") and city.get("center"), city["id"])
        for city_id in ids:
            self.assertIn('<option value="%s">' % city_id, form)
            self.assertIn('"%s": ' % city_id, submit)
        self.assertEqual(set(FOUND_VENUES) - set(ids), set())


class JanuaryRepairs(unittest.TestCase):
    def test_last_weeks_shows_stay_in_the_past(self):
        new_year = date(2027, 1, 1)
        self.assertEqual(adapters.infer_year(12, 31, new_year), 2026)
        self.assertEqual(adapters.infer_year(1, 8, new_year), 2027)
        self.assertEqual(adapters.infer_year(11, 20, new_year), 2027)
        self.assertEqual(adapters.infer_year(1, 8, date(2026, 12, 23)), 2027)

    def test_no_lineup_reads_the_title(self):
        event = normalize({"venue": "v", "title": "Queen Nation", "start": datetime(2027, 1, 8, 20), "artists": None,
                           "category": "music"}, ZoneInfo("America/Los_Angeles"))
        self.assertEqual(event["artists"], ["Queen Nation"])

    def test_yoshis_reads_every_night_once(self):
        link = "https://yoshis.com/events/buy-tickets/act-1/detail"
        night = '<li><div class="desc"><p class="date">January %d, 2027</p><h2><a\nhref="' + link + '">THE ACT</a></h2></div></li>'
        pages = {"https://yoshis.com/": '<li class="event-indv"><h3><a aria-label="THE ACT January 8, 2027 - 7:30PM - Buy Tickets" '
                                        'href="%s">THE ACT</a></h3><a href="https://www.etix.com/ticket/p/1/act">Tickets</a>' % link,
                 "https://yoshis.com/events/": night % 8 + night % 8 + night % 9}
        with mock.patch("time.sleep"):
            shows = adapters.yoshis({"url": "https://yoshis.com/", "venue": "yoshis"}, pages.get, date(2027, 1, 1))
        self.assertEqual([(s["title"], s["start"]) for s in shows],
                         [("The Act", datetime(2027, 1, 8, 19, 30)), ("The Act", datetime(2027, 1, 9, 19, 30))])
        self.assertEqual(shows[0]["ticket_url"], "https://www.etix.com/ticket/p/1/act")


if __name__ == "__main__":
    unittest.main()
