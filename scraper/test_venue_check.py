import socket
import unittest
import urllib.error
from datetime import datetime, timezone

import venue_check as vc

NOW = datetime(2027, 1, 1, 17, tzinfo=timezone.utc)
URL = "https://club.example/"


class FakeWeb:
    def __init__(self, pages):
        self.pages = pages

    def get(self, url):
        page = self.pages[url]
        if isinstance(page, Exception):
            raise page
        return page if isinstance(page, tuple) else (url, page)


def site(page, address="315 N 36th St, Seattle, WA 98103", **more):
    return vc.check_site({"name": "Club", "url": URL, "address": address}, FakeWeb(dict({URL: page}, **more)))


def kinds(result):
    return [k for k, _ in result[0]]


class Websites(unittest.TestCase):
    def test_same_address_in_another_spelling(self):
        self.assertEqual(site("<p>315 North 36th Street<br>Seattle</p>"), ([], "confirmed"))

    def test_address_changed(self):
        page = '<script type="application/ld+json">{"@type":"MusicVenue","address":{"streetAddress":"900 Pine St"}}</script>'
        self.assertEqual(kinds(site(page)), ["address"])
        self.assertEqual(kinds(site("<p>Visit: 900 Pine St, Seattle, WA 98101</p>")), ["address"])

    def test_same_building_written_differently(self):
        for page in ("<p>315 N 36 Street</p>", "<p>315 Troll Ave, Seattle, WA 98103</p>"):
            self.assertEqual(kinds(site(page)), [], page)

    def test_chain_or_event_addresses_prove_nothing(self):
        page = "<p>900 Pine St, Seattle, WA 98101</p><p>12 Oak Ave, Tacoma, WA 98402</p>"
        self.assertEqual(site(page), ([], "read"))
        event = '<script type="application/ld+json">{"@type":"MusicEvent","location":{"address":{"streetAddress":"900 Pine St"}}}</script>'
        self.assertEqual(site(event), ([], "read"))

    def test_address_found_on_contact_page(self):
        result = site('<a href="/contact">Contact</a>', **{URL + "contact": "315 N. 36th St"})
        self.assertEqual(result, ([], "confirmed"))

    def test_closed_and_moved_wording(self):
        self.assertEqual(kinds(site("315 N 36th St. After 20 years we have closed our doors.")), ["closed"])
        self.assertEqual(kinds(site("315 N 36th St. We've moved! Come see us.")), ["moved"])
        for fine in ("Box office closed Mondays", "Closed for a private event", "Doors closed at 10", "A film that moved audiences"):
            self.assertEqual(site("315 N 36th St " + fine), ([], "confirmed"), fine)

    def test_gone_parked_and_redirected(self):
        self.assertEqual(kinds(site(urllib.error.HTTPError(URL, 404, "", {}, None))), ["website-gone"])
        self.assertEqual(kinds(site(urllib.error.URLError(socket.gaierror(socket.EAI_NONAME, "x")))), ["website-gone"])
        self.assertEqual(kinds(site("This domain is for sale")), ["website-gone"])
        self.assertEqual(kinds(site(("https://other.example2/", "315 N 36th St"))), ["website-moved"])
        self.assertEqual(site(("https://www.club.example/home", "315 N 36th St")), ([], "confirmed"))

    def test_refusals_are_not_problems(self):
        for error in (urllib.error.HTTPError(URL, 403, "", {}, None), vc.Refused(), TimeoutError(),
                      urllib.error.URLError(socket.gaierror(socket.EAI_AGAIN, "x"))):
            found, result = site(error)
            self.assertEqual(found, [])
            self.assertNotIn(result, ("confirmed", "read", "gone"))


CITY = {"id": "seattle", "name": "Seattle", "center": (47.6, -122.3), "sources": [{"venue": "club", "url": URL}],
        "venues": {"club": {"name": "Club", "url": URL, "address": "315 N 36th St, Seattle, WA 98103"}}}


def feed(**more):
    base = {"generatedAt": "2027-01-01T12:00:00+00:00", "events": [], "sources": [],
            "venues": [dict(CITY["venues"]["club"], id="club")]}
    return dict(base, **more)


class Feed(unittest.TestCase):
    def check(self, **more):
        return [(v, k) for v, k, _ in vc.check_feed(CITY, feed(**more), NOW)]

    def test_healthy(self):
        self.assertEqual(self.check(), [])

    def test_problems(self):
        self.assertEqual(self.check(generatedAt="2026-12-28T12:00:00+00:00"), [(None, "stale")])
        self.assertEqual(self.check(sources=[{"source": "club", "ok": False, "error": "no events found"}]), [("club", "listings")])
        self.assertEqual(self.check(venues=[{"id": "x", "name": "X", "address": "1 A St", "lat": 34.0, "lon": -118.0}]), [("x", "map")])

    def test_duplicates_but_not_rooms(self):
        venues = [{"id": "a", "name": "Club", "address": "1 Oak Street, Kent"}, {"id": "b", "name": "The Club", "address": "1 Oak St"},
                  {"id": "c", "name": "Club Upstairs", "address": "1 Oak St"}]
        self.assertEqual(self.check(venues=venues), [("b", "duplicate")])


class History(unittest.TestCase):
    def run_with(self, page, previous):
        return vc.run([CITY], {"seattle": feed()}, previous, NOW, FakeWeb({URL: page}))

    def test_new_then_open_then_cleared(self):
        first = self.run_with("permanently closed", {})
        self.assertEqual(first["new"], ["seattle/club/closed"])
        first["open"][0]["since"] = "2026-12-01"
        second = self.run_with("permanently closed", first)
        self.assertEqual((second["new"], second["open"][0]["since"]), ([], "2026-12-01"))
        # A month the site can't be read says nothing about the problem.
        blocked = self.run_with(TimeoutError(), second)
        self.assertEqual([f["id"] for f in blocked["open"]], ["seattle/club/closed"])
        last = self.run_with("315 N 36th St", blocked)
        self.assertEqual((last["open"], len(last["fixed"])), ([], 1))
        self.assertIn("1 cleared", vc.markdown(last))


if __name__ == "__main__":
    unittest.main()
