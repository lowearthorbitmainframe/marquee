import contextlib
import io
import re
import sqlite3
import unittest
from datetime import datetime, timedelta, timezone
from unittest import mock

import weekly_report as wr

NOW = datetime(2026, 12, 21, 16, 0, tzinfo=timezone.utc)
SCHEMA = (wr.ROOT / "site" / "schema.sql").read_text()


def city(name, shows, venues=(), failed=(), hours=2):
    return {"name": name, "generated": NOW - timedelta(hours=hours), "venues": dict(venues), "shows": shows,
            "sources": {"old", "fresh"},
            "failed": {s: {"source": s, "error": e, "keptFromLastRun": k} for s, e, k in failed}}


def ago(**kwargs):
    return wr.iso(NOW - timedelta(**kwargs))


class WeeklyReport(unittest.TestCase):
    def setUp(self):
        # The real table definitions, so a query that doesn't fit the site's database fails here.
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.db.row_factory = sqlite3.Row
        self.db.executescript(SCHEMA)
        self.now = {"la": city("Los Angeles", 100, {"club": "The Club", "bar": "The Bar"},
                               [("old", "HTTP Error 403: Forbidden", 5), ("fresh", "no events found", 0)]),
                    "sf": city("San Francisco", 50, hours=40)}
        self.before = {"la": city("Los Angeles", 200, failed=[("old", "x", 5)]), "sf": city("San Francisco", 50)}
        self.records = []

    def build(self, **replace):
        fakes = {
            "d1": lambda sql, *p: [dict(r) for r in self.db.execute(sql, p)],
            "listings_now": lambda: self.now, "listings_at": lambda when: self.before,
            "refresh_runs": lambda start, end: [], "cloudkit_records": lambda: self.records,
            "app_store": lambda: {"version": "1.0", "rating": 0, "ratings": 0, "reviews": []}}
        fakes.update(replace)
        self.log = io.StringIO()
        with mock.patch.multiple(wr, **fakes), contextlib.redirect_stdout(self.log):
            return wr.Report(*wr.week_ending(NOW), NOW).build()

    def request(self, kind, venue, venue_id, **when):
        self.db.execute("INSERT INTO listing_requests (id, created, kind, venue, venue_id, region, name, email) "
                        "VALUES (?, ?, ?, ?, ?, 'la', 'Sam', 'sam@example.com')", (venue + kind, ago(**when), kind, venue, venue_id))

    def event(self, install, name, props=None, build="store", **when):
        self.db.execute("INSERT INTO events (ts, day, install, session, name, region, props, build) VALUES (?, ?, ?, 's', ?, 'la', ?, ?)",
                        (ago(**when), ago(**when)[:10], install, name, props, build))

    def test_week_is_seven_whole_days_in_los_angeles(self):
        start, end = wr.week_ending(NOW)
        self.assertEqual((start.isoformat(), end.isoformat()), ("2026-12-14T00:00:00-08:00", "2026-12-21T00:00:00-08:00"))

    def test_late_removals_stay_until_the_venue_is_gone(self):
        self.request("remove", "The Club", "club", days=30)
        self.request("remove", "Gone Venue", "gone", days=30)
        self.request("remove", "The Bar", "bar", hours=20)
        attention = " ".join(self.build().attention)
        self.assertIn("The Club asked to be removed", attention)
        self.assertNotIn("Gone Venue", attention)
        self.assertNotIn("The Bar", attention)

    def test_listing_problems(self):
        report = self.build()
        attention = " ".join(report.attention)
        self.assertIn("San Francisco listings haven't refreshed for 40 hours", attention)
        self.assertIn("Los Angeles dropped from 200 to 100 shows", attention)
        sections = dict(report.sections)
        self.assertEqual([r[0] for r in sections["Venue sources that started failing"]], ["fresh, Los Angeles"])
        self.assertEqual([r[0] for r in sections["Venue sources still failing"]], ["old, Los Angeles"])

    def test_usage_counts_only_the_week_and_store_builds(self):
        self.event("a", "session_start", days=2)
        self.event("a", "session_end", '{"secs": "90"}', days=2)
        self.event("a", "ticket", '{"title": "Big Show", "venue": "The Club"}', days=2)
        self.event("b", "session_start", days=9)
        self.event("c", "session_start", build="debug", days=2)
        rows = dict(dict(self.build().sections)["App use"])
        self.assertEqual(rows["People who used the app: 1"], "same as last week")
        self.assertIn("Average visit: 1.5 min", rows)
        self.assertEqual(rows["Top shows by ticket taps"], "Big Show (1)")
        self.assertEqual(rows["Top cities"], "Los Angeles (1)")

    def test_messages_are_escaped_and_never_logged(self):
        self.records = [{"kind": "feedback-problem", "name": "<script>alert(1)</script>", "website": "pat@example.com",
                         "created": NOW - timedelta(days=1)},
                        {"kind": "music", "name": "Old Room", "created": NOW - timedelta(days=20)}]
        self.request("change", "The Bar", "bar", days=1)
        report = self.build()
        self.assertNotIn("<script>", report.html())
        self.assertIn("pat@example.com", report.text())
        self.assertNotIn("Old Room", report.text())
        self.assertNotRegex(self.log.getvalue(), r"@|script|Bar")

    def test_one_broken_part_does_not_stop_the_rest(self):
        def broken():
            raise RuntimeError("secret detail about pat@example.com")

        def missing():
            raise wr.NotConnected
        report = self.build(cloudkit_records=broken, app_store=missing)
        self.assertEqual((len(report.gaps), len(report.unconnected)), (1, 1))
        self.assertIn("Listings", dict(report.sections))
        self.assertNotIn("pat@", self.log.getvalue() + report.text())

    def test_only_reads(self):
        source = (wr.ROOT / "reports" / "weekly_report.py").read_text()
        self.assertIsNone(re.search(r"\b(UPDATE|INSERT|DELETE)\b|records/modify", source))


if __name__ == "__main__":
    unittest.main()
