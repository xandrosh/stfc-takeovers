import alliances.alliances as alliances
import zones.rank as rank
import zones.zones as zones

import csv
import re

KEYWORD_ALLIANCE_NAME = 'alliance'
KEYWORD_ALLIANCE_STATUS = 'status'

KEYWORD_REMINDER_DEFTIME = '{TIME}'
KEYWORD_REMINDER_SYSTEM = '{SYSTEM}'
KEYWORD_REMINDER_ALLIANCE = '{ALLY}'
KEYWORD_REMINDER_WEEKDAY = '{DAY}'

KEYWORD_SYSTEM_DATETIME = 'time'
KEYWORD_SYSTEM_NAME = 'system'
KEYWORD_SYSTEM_RANK = 'rank'

# English -> Spanish weekday mapping used for header rendering
WEEKDAY_SPANISH = {
    'Monday': 'Lunes',
    'Tuesday': 'Martes',
    'Wednesday': 'Miércoles',
    'Thursday': 'Jueves',
    'Friday': 'Viernes',
    'Saturday': 'Sábado',
    'Sunday': 'Domingo'
}

INPUT_FILE_TEMPLATE_ENTRY = 'entry.tmpl'
INPUT_FILE_ALLIANCES = 'alliances.csv'
INPUT_FILE_ZONES = 'zones.csv'

def main () -> None:
    # TESTING zones BEGIN
    foo1 = rank.Rank(3)
    foo1 = rank.Rank("3*")
    baz2 = rank.Rank(1)
    baz3 = rank.Rank("2")
    bar4 = rank.Rank(3)
    bar7 = rank.Rank("  2  ")
    bar8 = rank.Rank("  3*  ")
    # Expected Fails
    # baz5 = rank.Rank(4)
    # baz6 = rank.Rank("2&^&*^&^")
    # bar8 = rank.Rank("  3   *  ")

    # zone1 = zones.Zone("Weyland", BORG, 5, "Friday 1PM UTC")

    # TESTING alliances BEGIN
    ba = alliances.Alliance("BOIM", 'ally')
    bb = alliances.Alliance("TEND", 'neutral')
    # Expected Fails
    # bc = alliances.Alliance("KHAN", 3)

    ally_mgr = load_allys()
    zone_mgr = load_zones('na')

    ally_zones = marshall_defenses(ally_mgr, zone_mgr)
    generate_reminders(ally_zones)

def load_allys() -> None:
    print("began load_allys")
    ally_mgr = alliances.AllyMgr()
    with open(INPUT_FILE_ALLIANCES, 'r') as allyFile:
        ally_reader = csv.DictReader(allyFile)

        assert KEYWORD_ALLIANCE_NAME in ally_reader.fieldnames
        assert KEYWORD_ALLIANCE_STATUS in ally_reader.fieldnames

        for line in ally_reader:
            ally_mgr.addAlly(alliances.Alliance(line[KEYWORD_ALLIANCE_NAME], line[KEYWORD_ALLIANCE_STATUS]))

    print("completed load_allys")
    return ally_mgr

def load_zones(region) -> None:
    print("began load_zones")
    zone_mgr = zones.ZoneMgr()
    with open(INPUT_FILE_ZONES, 'r') as zoneFile:
        zone_reader = csv.DictReader(zoneFile)

        assert KEYWORD_SYSTEM_DATETIME in zone_reader.fieldnames
        assert KEYWORD_SYSTEM_NAME in zone_reader.fieldnames
        assert KEYWORD_SYSTEM_RANK in zone_reader.fieldnames

        for line in zone_reader:
            zone_mgr.addZone(zones.Zone(
                line[KEYWORD_SYSTEM_NAME],
                line[KEYWORD_ALLIANCE_NAME],
                rank.Rank(line[KEYWORD_SYSTEM_RANK]),
                line[KEYWORD_SYSTEM_DATETIME],
                region))
    print("completed load_zones")
    return zone_mgr

def marshall_defenses(ally_mgr, zone_mgr) -> dict:
    all_zones = zone_mgr.reportZones()

    ally_zones = {}

    for day in all_zones.keys():
        day_defenses = []

        for zone in all_zones[day]:
            if ally_mgr.getAllyDefend(zone.getAlliance()):
                day_defenses.append(zone)

        day_defenses.sort(key=lambda x: x.getRegionalDefenseTime().strftime('%H'))

        ally_zones[day] = day_defenses
    return ally_zones

def generate_reminders(defenses) -> None:
    with open(INPUT_FILE_TEMPLATE_ENTRY) as entryFile:
        template = entryFile.read()

    for day in defenses.keys():
        # Prepare header and per-entry template. If the template contains a DAY placeholder
        # on one of its lines, treat the first such line as the file header and use the
        # remainder of the template for each zone entry.
        header_line = None
        per_entry_template = template
        # combined weekday header: English/Spanish (if available)
        spanish = WEEKDAY_SPANISH.get(day, '')
        # format without spaces around the slash: "English/Spanish"
        combined_day = f"{day}/{spanish}" if spanish else day
        if ('{{DAY}}' in template) or (KEYWORD_REMINDER_WEEKDAY in template):
            lines = template.splitlines()
            for i, ln in enumerate(lines):
                if ('{{DAY}}' in ln) or (KEYWORD_REMINDER_WEEKDAY in ln):
                    # render header line (with English/Spanish) and remove it from per-entry template
                    header_line = ln.replace('{{DAY}}', combined_day).replace(KEYWORD_REMINDER_WEEKDAY, combined_day)
                    # remove the header line from the lines list
                    remaining = lines[:i] + lines[i+1:]
                    # keep original line endings by joining with '\n'
                    per_entry_template = "\n".join(remaining)
                    # also replace any remaining DAY placeholders in the per-entry template
                    per_entry_template = per_entry_template.replace('{{DAY}}', combined_day)
                    per_entry_template = per_entry_template.replace(KEYWORD_REMINDER_WEEKDAY, combined_day)
                    break

        with open('reminder_'+day+'.txt', 'w') as dayFile:
            if header_line:
                dayFile.write(header_line + "\n\n")
            else:
                # If no DAY placeholder, write a simple weekday header (English / Spanish when available)
                dayFile.write(combined_day + "\n\n")

            for zone in defenses[day]:
                takeover = re.sub(KEYWORD_REMINDER_DEFTIME, zone.getDefenseDiscordTime(), per_entry_template)
                takeover = re.sub(KEYWORD_REMINDER_SYSTEM, zone.getName(), takeover)
                takeover = re.sub(KEYWORD_REMINDER_ALLIANCE, zone.getAlliance(), takeover)
                takeover = takeover + "\n"
                dayFile.write(takeover)

if __name__ == '__main__':
    main()
