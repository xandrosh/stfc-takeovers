import zones.rank as rank

import calendar
import datetime
import re
from zoneinfo import ZoneInfo

# Developers Note: The datetime module cannot parse a weekday (Tuesday)
# alone without a numerical date. All text dates are interpreted as
# "Monday". The textual week days have been hardcoded instead of
# pulling in external modules.
ALLOWED_WEEKDAYS = list(calendar.day_name)

# Developer's Note: Python is not happy converting "early" dates into
# epoch time via the timestamp() function, so arbitrarily use a more
# modern year. Additionally import outside Daylight Savings Time to
# avoid DST complications.
ARBITRARY_DATE_PREFIX = "2000 06 01 "

DEFENSE_OFFSET_HOURS = {
    'eu': 1,
    'na': 7
}

ALLOWED_REGIONS = DEFENSE_OFFSET_HOURS.keys()

class Zone:
    def __init__(self, name, alliance, zone_rank, defense_time, region, tz_name=None, note=None) -> None:
        assert region in ALLOWED_REGIONS
        self.region = region
        self.name = name
        self.alliance = alliance

        assert isinstance(zone_rank, rank.Rank)
        self.rank = zone_rank

        # store timezone name (IANA) for regional conversions; may be None
        self.tz_name = tz_name
        # optional short note/flag describing the entry (e.g. DEFENSE, HIGH_RISK)
        self.note = note or ''

        # Parse the weekday and time from the input (e.g. "monday 1pm UTC")
        defense_time = defense_time.strip()
        defense_time_lc = defense_time.lower()

        pattern = r"^([a-z]{6,9}) ([\d]{1,2}[a-z]{2}) utc$"
        m = re.match(pattern, defense_time_lc)
        assert m is not None

        weekday = m.group(1).capitalize()
        assert weekday in ALLOWED_WEEKDAYS

        # store weekday index (0=Monday ... 6=Sunday)
        self.weekday_index = ALLOWED_WEEKDAYS.index(weekday)

        # parse just the time portion to obtain hour/minute (use an arbitrary date)
        tmp = datetime.datetime.strptime(ARBITRARY_DATE_PREFIX + m.group(2), "%Y %m %d %I%p")
        self.hour = tmp.hour
        self.minute = tmp.minute

        # We no longer store a canonical arbitrary UTC datetime; instead we'll
        # compute the next occurrence relative to 'now' when needed. This allows
        # correct DST-aware conversions per actual calendar dates.
        return

    def getAlliance(self) -> str:
        return self.alliance
    def getName(self) -> str:
        return self.name
    def getNote(self) -> str:
        return self.note
    def getDefenseDiscordTime(self) -> str:
        # Use the next occurrence in UTC for the Discord epoch timestamp
        epoch = int(self.getDefenseTime().timestamp())
        return "<t:" + str(epoch) + ":t>"
    def getDefenseTime(self) -> datetime.datetime:
        # Return the next occurrence as a UTC datetime
        return self.getNextOccurrence()
    def getDefenseWeekday(self) -> str:
        adjusted = self.getRegionalDefenseTime()
        return adjusted.strftime('%A')
    def getRegionalDefenseTime(self) -> datetime.datetime:
        # Compute the next occurrence (in UTC) and convert it to the zone's
        # local time for display. The stored hour/minute are in UTC (parsed
        # from the input which uses 'UTC'), so compute the next UTC occurrence
        # first, then convert to the requested timezone (ZoneInfo) which will
        # apply DST rules correctly.
        #
        # If no tz_name provided or ZoneInfo fails, return the UTC occurrence.
        try:
            utc_next = self._compute_next_utc_occurrence()
        except Exception:
            # fallback: return a naive UTC datetime constructed from now
            return datetime.datetime.now(datetime.timezone.utc)

        if self.tz_name:
            try:
                tz = ZoneInfo(self.tz_name)
                return utc_next.astimezone(tz)
            except Exception:
                return utc_next

        # final fallback: return UTC occurrence
        return utc_next

    def _compute_next_local_occurrence(self, tz: datetime.tzinfo, reference: datetime.datetime = None) -> datetime.datetime:
        """(deprecated) kept for compatibility; prefer _compute_next_utc_occurrence."""
        return self._compute_next_utc_occurrence().astimezone(tz)

    def _compute_next_utc_occurrence(self, reference: datetime.datetime = None) -> datetime.datetime:
        """Return the next weekly occurrence as a timezone-aware UTC datetime.

        The stored hour/minute are interpreted as UTC (because input times use
        the 'UTC' suffix). This computes the next date/time in UTC matching
        the configured weekday and time.
        """
        from datetime import timedelta

        if reference is None:
            now_utc = datetime.datetime.now(datetime.timezone.utc)
        else:
            now_utc = reference.astimezone(datetime.timezone.utc)

        today_idx = now_utc.weekday()
        days_ahead = (self.weekday_index - today_idx) % 7

        event_time_today_utc = datetime.datetime.combine(now_utc.date(), datetime.time(self.hour, self.minute), tzinfo=datetime.timezone.utc)
        if days_ahead == 0 and event_time_today_utc <= now_utc:
            days_ahead = 7

        target_date = now_utc.date() + datetime.timedelta(days=days_ahead)
        utc_dt = datetime.datetime.combine(target_date, datetime.time(self.hour, self.minute), tzinfo=datetime.timezone.utc)
        return utc_dt

    def getNextOccurrence(self) -> datetime.datetime:
        """Return the next occurrence as a UTC datetime."""
        local = self.getRegionalDefenseTime()
        # convert to UTC
        return local.astimezone(datetime.timezone.utc)
        
    
class ZoneMgr:
    def __init__(self) -> None:
        self.zone_dict = {}

        return

    def addZone(self, new_zone) -> None:
        assert isinstance(new_zone, Zone)
        
        boink_weekday = new_zone.getDefenseWeekday()
        print("ALEXBOINK2 the weekday")
        print(boink_weekday)

        if new_zone.getDefenseWeekday() not in self.zone_dict:
            self.zone_dict[new_zone.getDefenseWeekday()] = []

        self.zone_dict[new_zone.getDefenseWeekday()].append(new_zone)

    def reportZones(self) -> dict:
        return self.zone_dict