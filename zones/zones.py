import zones.rank as rank

import calendar
import datetime
import re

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
    def __init__(self, name, alliance, zone_rank, defense_time, region) -> None:
        assert region in ALLOWED_REGIONS
        self.region = region
        self.name = name
        self.alliance = alliance

        assert isinstance(zone_rank, rank.Rank)
        self.rank = zone_rank

        # ALEXDEBUG this is storing defense time
        defense_time = defense_time.strip()
        defense_time = defense_time.lower()

        pattern = r"^([a-z]{6,9}) ([\d]{1,2}[a-z]{2}) utc$"
        m = re.match(pattern, defense_time)

        # TODO need a better error handling than assert
        assert m != None

        weekday = m.group(1).capitalize()
        print("ALEX vetting day")
        print(weekday)
        assert weekday in ALLOWED_WEEKDAYS

        # Days of the week cannot be parsed without a day of the month. Create
        # a datetime for the first day of the month and then shift it.
        defense_time_naive = datetime.datetime.strptime(
            ARBITRARY_DATE_PREFIX + m.group(2), "%Y %m %d %I%p")

        # The datetime object created above is 'naive' and does not have an
        # intrinsic timezone. This data is coming in as UTC and we want to
        # explicitly set it.
        defense_time_utc = defense_time_naive.replace(tzinfo=datetime.timezone.utc)

        previous_monday = defense_time_utc + datetime.timedelta(-defense_time_utc.weekday())

        self.defense_time = previous_monday + datetime.timedelta(days= ALLOWED_WEEKDAYS.index(weekday))

        print("ALEXDEBUG the defense day")
        print(self.defense_time.strftime("%A"))

        return

    def getAlliance(self) -> str:
        return self.alliance
    def getName(self) -> str:
        return self.name
    def getDefenseDiscordTime(self) -> str:
        epoch = int(self.getDefenseTime().timestamp())
        return "<t:" + str(epoch) + ":t>"
    def getDefenseTime(self) -> datetime.datetime:
        return self.defense_time
    def getDefenseWeekday(self) -> str:
        adjusted = self.getRegionalDefenseTime()

        return adjusted.strftime('%A')
    def getRegionalDefenseTime(self) -> datetime.datetime:
        return self.defense_time - datetime.timedelta(hours= DEFENSE_OFFSET_HOURS[self.region])
        
    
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