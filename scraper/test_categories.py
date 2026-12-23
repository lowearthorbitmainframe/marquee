import copy
import unittest

from categories import act_keys, check, load_decisions


def show(title, category, venue, artists=None, source="app.ticketmaster.com"):
    return {"id": title + venue, "title": title, "category": category, "venueId": venue, "source": source,
            "artists": [title] if artists is None else artists, "start": "2027-01-25T20:00:00-08:00"}


def feeds(*events):
    return {"los-angeles": {"city": {"name": "Los Angeles"}, "venues": [], "events": list(events)}}


def run(*events, decisions=None, records=None):
    """The categories the shows end up with, and the names that need a decision."""
    data = feeds(*events)
    _, _, questions = check(data, decisions or {}, records or {})
    return [e["category"] for e in data["los-angeles"]["events"]], [q["name"] for q in questions]


class CategoryTests(unittest.TestCase):
    def test_other_takes_the_category_of_the_acts_other_shows(self):
        self.assertEqual(run(show("Patton Oswalt", "other", "largo"),
                             show("Patton Oswalt and Friends", "comedy", "kavli")), (["comedy", "comedy"], []))

    def test_music_rooms_default_gives_way_to_a_comedy_listing(self):
        self.assertEqual(run(show("Luke Kidgell", "music", "tavern", source="tavern"),
                             show("Luke Kidgell: Big Tour", "comedy", "improv", ["Luke Kidgell"])),
                         (["comedy", "comedy"], []))

    def test_known_musician_sharing_a_name_is_asked_about(self):
        categories, questions = run(show("Water Tower", "music", "jazz-center", source="jazz-center"),
                                    show("Water Tower", "comedy", "largo"),
                                    records={"watertower": {"genre": "Bluegrass"}})
        self.assertEqual((categories, questions), (["music", "comedy"], ["Water Tower"]))

    def test_split_evidence_is_asked_about_and_left_alone(self):
        self.assertEqual(run(show("Bob Example", "comedy", "a"), show("Bob Example", "theater", "b"),
                             show("Bob Example", "theater", "c")),
                         (["comedy", "theater", "theater"], ["Bob Example"]))

    def test_decisions_win_and_varies_stops_the_question(self):
        events = [show("Bob Example", "comedy", "a"), show("Bob Example", "theater", "b"), show("Bob Example", "theater", "c")]
        self.assertEqual(run(*copy.deepcopy(events), decisions={"bobexample": "comedy"}), (["comedy"] * 3, []))
        self.assertEqual(run(*events, decisions={"bobexample": "varies"}), (["comedy", "theater", "theater"], []))

    def test_acts_waiting_for_an_answer_are_left_alone(self):
        self.assertEqual(run(show("John Example", "other", "a"), show("John Example", "theater", "b"),
                             decisions={"johnexample": "ask"}), (["other", "theater"], ["John Example"]))

    def test_corrections_are_not_evidence_and_can_be_undone(self):
        data = feeds(show("Patton Oswalt", "other", "largo"), show("Patton Oswalt", "comedy", "kavli"))
        check(data, {}, {})
        events = data["los-angeles"]["events"]
        self.assertEqual((events[0]["category"], events[0]["sourceCategory"]), ("comedy", "other"))
        self.assertEqual(check(data, {}, {})[0], set())  # A second run changes nothing.
        events.pop()
        check(data, {}, {})
        self.assertEqual(events[0]["category"], "other")
        self.assertNotIn("sourceCategory", events[0])

    def test_films_and_exhibitions_are_left_alone(self):
        self.assertEqual(run(show("Annie Example", "film", "cinema"), show("Annie Example", "theater", "stage")),
                         (["film", "theater"], []))

    def test_stage_shows_and_plain_other_events(self):
        self.assertEqual(run(show("Kansas City Ballet: The Nutcracker", "other", "kauffman"),
                             show("Trivia Tuesday", "other", "bar")), (["theater", "other"], []))

    def test_symphony_concerts_are_music_but_ballets_are_not(self):
        self.assertEqual(run(show("Mahler Symphony No. 1", "theater", "hall", ["Florida Orchestra"]),
                             show("Swan Lake Ballet with the Tucson Symphony", "theater", "hall"))[0], ["music", "theater"])

    def test_title_naming_its_category_stays(self):
        events = [show("Emo Night Brooklyn", "party", "a")] + [show("Emo Night Brooklyn", "music", v) for v in "bcdefg"]
        self.assertEqual(run(*events)[0][0], "party")

    def test_act_keys(self):
        self.assertEqual(act_keys(show("80s vs 90s", "music", "a", ["80s"])), ["80svs90s"])
        self.assertEqual(act_keys(show("Closed for Private Event", "music", "a")), [])
        self.assertEqual(act_keys(show("Hadestown (Touring) - Ages 8+", "theater", "a", ["Hadestown (NY)"])), ["hadestown"])

    def test_decisions_file_is_valid(self):
        self.assertEqual(load_decisions()["davidcross"], "comedy")


if __name__ == "__main__":
    unittest.main()
