import unittest

from scrape import merge_venues
from venues import CITIES, MERGED_VENUES


def show(id, venue, start, title="Act", source="a", **more):
    return dict({"id": id, "venueId": venue, "start": start, "title": title, "artists": [title], "source": source}, **more)


def merged(*shows):
    events = {e["id"]: e for e in shows}
    venues = {"new": {"id": "new", "name": "Hall"}, "old": {"id": "old", "name": "The Hall", "lat": 1.0}}
    merge_venues(events, venues, {"old": "new"})
    return events, venues


class MergeVenues(unittest.TestCase):
    def test_shows_move_and_keep_their_ids(self):
        events, venues = merged(show("1", "old", "2027-01-05T20:00:00-08:00"))
        self.assertEqual(events["1"]["venueId"], "new")
        self.assertEqual(venues, {"new": {"id": "new", "name": "Hall", "lat": 1.0, "formerIds": ["old"]}})

    def test_one_copy_of_a_show_stays(self):
        events, _ = merged(show("1", "new", "2027-01-05T20:00:00-08:00"),
                           show("2", "old", "2027-01-05T20:00:00-08:00", "Act: The Tour"))
        self.assertEqual([(e["id"], e["formerIds"]) for e in events.values()], [("1", ["2"])])

    def test_doors_and_show_times_are_one_show(self):
        events, _ = merged(show("1", "new", "2027-01-05T20:00:00-08:00"),
                           show("2", "old", "2027-01-05T19:00:00-08:00", source="b"))
        self.assertEqual(list(events), ["1"])

    def test_early_and_late_sets_stay_apart(self):
        events, _ = merged(show("1", "new", "2027-01-05T19:00:00-08:00"), show("2", "old", "2027-01-05T21:30:00-08:00"))
        self.assertEqual(len(events), 2)

    def test_two_untimed_shows_need_one_name(self):
        midnight = "2027-01-05T00:00:00-08:00"
        events, _ = merged(show("1", "new", midnight, "A", timeTBA=True), show("2", "old", midnight, "B", timeTBA=True))
        self.assertEqual(len(events), 2)

    def test_list_keeps_venues_typed_by_hand(self):
        cities = {c["id"]: c for c in CITIES}
        for city, pairs in MERGED_VENUES.items():
            for old, kept in pairs.items():
                self.assertNotIn(old, cities[city]["venues"])
                self.assertNotIn(kept, pairs)


if __name__ == "__main__":
    unittest.main()
