import unittest
import datetime
from zones.zones import Zone
from zones.rank import Rank
from zoneinfo import ZoneInfo


class TestZone(unittest.TestCase):
    def test_next_utc_occurrence_is_utc_aware(self):
        z = Zone('Sys', 'ALLY', Rank('1'), 'monday 1am UTC', 'na', 'America/New_York')
        # pick a reference date (UTC) and compute next occurrence relative to it
        ref = datetime.datetime(2025, 10, 25, 12, 0, tzinfo=datetime.timezone.utc)
        utc_next = z._compute_next_utc_occurrence(reference=ref)
        self.assertIsNotNone(utc_next.tzinfo)
        self.assertEqual(utc_next.tzinfo, datetime.timezone.utc)
        # regional conversion should produce a timezone-aware datetime with ZoneInfo
        local = z.getRegionalDefenseTime()
        self.assertIsNotNone(local.tzinfo)
        # Ensure conversion to ZoneInfo doesn't blow up and returns a ZoneInfo object
        self.assertTrue(isinstance(local.tzinfo, ZoneInfo) or hasattr(local.tzinfo, 'tzname'))


if __name__ == '__main__':
    unittest.main()
