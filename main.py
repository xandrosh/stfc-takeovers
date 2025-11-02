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
KEYWORD_REMINDER_NOTE = '{NOTE}'

KEYWORD_SYSTEM_DATETIME = 'time'
KEYWORD_SYSTEM_NAME = 'system'
KEYWORD_SYSTEM_RANK = 'rank'
KEYWORD_SYSTEM_TZ = 'tz'
KEYWORD_SYSTEM_NOTE = 'note'

# Backwards-compat: region -> representative IANA timezone. Used when a row
# does not provide an explicit `tz` column.
REGION_TIMEZONES = {
    'eu': 'Europe/Berlin',
    'na': 'America/New_York'
}

ALLOWED_REGIONS = REGION_TIMEZONES.keys()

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

# map common note keywords to emoji (based on footer.txt)
NOTE_EMOJI_MAP = {
    'NO RISK': ':tropical_drink:',
    'LOW RISK': ':green_circle:',
    'MEDIUM RISK': ':yellow_circle:',
    'HIGH RISK': ':red_circle:',
    'DEFINITE DANGER': ':fire:',
    'DEFENSE': ':shield:',
    'CAPTURE': ':crossed_swords:',
    'PASSING': ':scales:'
}

def map_note_to_emoji(note: str) -> str:
    if not note:
        return ''
    note = note.strip()
    # if it already looks like an emoji shortcode or contains ':' assume it's ready
    if ':' in note:
        return note
    key = note.upper()
    return NOTE_EMOJI_MAP.get(key, note)


def write_footer_from_map(path: str = 'footer.txt') -> None:
    """Write a simple footer file from NOTE_EMOJI_MAP so the legend stays
    synchronized with the code. Each line will be written as:

        {emoji} = {KEY}

    where KEY is the canonical map key (e.g. DEFENSE).
    """
    # Optional human-readable descriptions (English / Spanish) for each note key.
    # Keep keys uppercase and in sync with NOTE_EMOJI_MAP.
    NOTE_DESCRIPTIONS = {
        'NO RISK': 'no risk / sin riesgo',
        'LOW RISK': 'low risk / riesgo bajo',
        'MEDIUM RISK': 'medium risk / riesgo medio',
        'HIGH RISK': 'high risk / riesgo alto',
        'DEFINITE DANGER': 'definite danger / peligro definido',
        'DEFENSE': 'defense / defensa',
        'CAPTURE': 'capture / lucha para capturar',
        'PASSING': 'passing territory / pasar territorio'
    }

    # Write footer lines in the editable form: "{emoji} = KEY | english / spanish"
    lines = []
    for key, emoji in NOTE_EMOJI_MAP.items():
        desc = NOTE_DESCRIPTIONS.get(key, key)
        lines.append(f"{emoji} = {key} | {desc}")

    with open(path, 'w') as fh:
        fh.write('\n'.join(lines) + '\n')


def parse_footer_to_map(path: str = 'footer.txt') -> tuple:
    """Parse footer.txt in the editable format:

    Each non-empty line should be:
        {emoji} = KEY | english / spanish

    Returns (note_emoji_map, descriptions_map) where note_emoji_map maps KEY -> emoji
    and descriptions_map maps KEY -> description string.
    If parsing fails, raises ValueError.
    """
    note_map = {}
    desc_map = {}
    try:
        with open(path, 'r') as fh:
            for raw in fh:
                line = raw.strip()
                if not line:
                    continue
                # Expected format: emoji = KEY | desc
                # Split on '=' first
                if '=' not in line:
                    raise ValueError(f"Invalid footer line (no '='): {line}")
                left, right = line.split('=', 1)
                emoji = left.strip()
                # right should be: KEY | desc (desc optional)
                parts = right.split('|', 1)
                key = parts[0].strip().upper()
                desc = parts[1].strip() if len(parts) > 1 else key
                note_map[key] = emoji
                desc_map[key] = desc
    except FileNotFoundError:
        raise

    return note_map, desc_map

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
            # timezone: prefer explicit tz column, otherwise fall back to region mapping
            tz = line.get(KEYWORD_SYSTEM_TZ)
            if not tz or tz.strip() == '':
                tz = REGION_TIMEZONES.get(region)

            # optional note/flag column to label each entry (e.g. DEFENSE, HIGH_RISK)
            note = line.get(KEYWORD_SYSTEM_NOTE, '')

            zone_mgr.addZone(zones.Zone(
                line[KEYWORD_SYSTEM_NAME],
                line[KEYWORD_ALLIANCE_NAME],
                rank.Rank(line[KEYWORD_SYSTEM_RANK]),
                line[KEYWORD_SYSTEM_DATETIME],
                region,
                tz,
                note))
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

        # Sort by the actual regional datetime so ordering respects minutes and DST-adjusted times
        day_defenses.sort(key=lambda x: x.getRegionalDefenseTime())

        ally_zones[day] = day_defenses
    return ally_zones

def generate_reminders(defenses) -> None:
    # Prefer to read an editable footer.txt (one-per-line) to allow non-technical users
    # to edit note keywords and descriptions. If footer.txt is missing or cannot be
    # parsed, write it from the canonical NOTE_EMOJI_MAP so maintainers have a starting
    # template.
    global NOTE_EMOJI_MAP
    try:
        parsed_map, parsed_desc = parse_footer_to_map('footer.txt')
        # Replace the in-memory map with the parsed one
        # If the parsed footer doesn't contain any of the canonical keys (e.g. it
        # contains only descriptions), regenerate the footer from the canonical
        # NOTE_EMOJI_MAP so keys like 'DEFENSE' are available as lookups.
        if not (set(parsed_map.keys()) & set(NOTE_EMOJI_MAP.keys())):
            # regenerate a canonical editable footer and re-parse
            try:
                write_footer_from_map('footer.txt')
                parsed_map, parsed_desc = parse_footer_to_map('footer.txt')
            except Exception:
                # fall back to the parsed map if writing/parsing fails
                pass

        NOTE_EMOJI_MAP = parsed_map
    except FileNotFoundError:
        # footer missing: generate from canonical mapping
        try:
            write_footer_from_map('footer.txt')
        except Exception:
            pass
    except ValueError:
        # malformed footer: regenerate from canonical mapping (don't raise)
        try:
            write_footer_from_map('footer.txt')
        except Exception:
            pass

    with open(INPUT_FILE_TEMPLATE_ENTRY) as entryFile:
        template = entryFile.read()
    # read footer text if present (editable multi-line). We'll collapse it to a
    # single line when writing reminders so Discord output stays brief.
    footer_text = ''
    try:
        with open('footer.txt', 'r') as f:
            footer_text = f.read()
            # normalize trailing newlines
            footer_text = footer_text.rstrip('\n')
    except FileNotFoundError:
        footer_text = ''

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
                    # strip any accidental leading/trailing blank lines from the per-entry template
                    per_entry_template = per_entry_template.lstrip('\n').rstrip()
                    # also replace any remaining DAY placeholders in the per-entry template
                    per_entry_template = per_entry_template.replace('{{DAY}}', combined_day)
                    per_entry_template = per_entry_template.replace(KEYWORD_REMINDER_WEEKDAY, combined_day)
                    break

        with open('reminder_'+day+'.txt', 'w') as dayFile:
            if header_line:
                # write header followed by a single blank line before the first entry
                dayFile.write(header_line + "\n\n")
            else:
                # If no DAY placeholder, write a simple weekday header (English/Spanish when available)
                dayFile.write(combined_day + "\n\n")

            for zone in defenses[day]:
                # Prepare replacements
                time_val = zone.getDefenseDiscordTime()
                system_val = zone.getName()
                ally_val = zone.getAlliance()

                # Map note to emoji if provided
                note_val = ''
                note_emoji = ''
                if hasattr(zone, 'getNote'):
                    note_val = (zone.getNote() or '').strip()
                    note_emoji = map_note_to_emoji(note_val)

                # If template contains {NOTE}, substitute emoji (or raw note)
                entry = per_entry_template
                entry = re.sub(KEYWORD_REMINDER_NOTE, note_emoji or note_val, entry)

                # Replace time. If we have an emoji, put it directly before the time
                if note_emoji:
                    entry = re.sub(KEYWORD_REMINDER_DEFTIME, f"{note_emoji} {time_val}", entry)
                else:
                    entry = re.sub(KEYWORD_REMINDER_DEFTIME, time_val, entry)

                entry = re.sub(KEYWORD_REMINDER_SYSTEM, system_val, entry)
                entry = re.sub(KEYWORD_REMINDER_ALLIANCE, ally_val, entry)

                # If template did not include a {NOTE} placeholder and note exists but
                # wasn't mapped to emoji (e.g., freeform text), prepend it on the same line
                if (KEYWORD_REMINDER_NOTE not in per_entry_template) and note_val and not note_emoji:
                    # insert before the time token if present, otherwise at start
                    if time_val in entry:
                        entry = entry.replace(time_val, f"[{note_val}] {time_val}", 1)
                    else:
                        entry = f"[{note_val}] " + entry

                entry = entry + "\n"
                dayFile.write(entry)

            # append footer if available — collapse multi-line footer into a
            # single semicolon-separated line for brevity in Discord messages.
            if footer_text:
                lines = [ln.strip() for ln in footer_text.splitlines() if ln.strip()]
                footer_line = '; '.join(lines)
                dayFile.write("\n" + footer_line + "\n")

if __name__ == '__main__':
    main()
