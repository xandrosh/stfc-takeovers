stfc-takeovers
================

Small utility to generate Discord-style takeover reminder files from CSV data.

Summary of today's updates
--------------------------
- Timezone/DST support: `zones.csv` may include an optional `tz` column with an IANA timezone (e.g. `Europe/London`). When present the script will convert the stored UTC weekly time into the zone's local time (DST-aware). If `tz` is missing the code falls back to a region-to-timezone mapping defined in `main.py`.
- Bilingual headers: reminder files use an English/Spanish weekday header like `Friday/Viernes` (no spaces around '/').
- Note/emoji column: `zones.csv` now supports a `note` column (example values: `DEFENSE`, `RISK`, or you can supply an emoji shortcode). The script maps known keywords to emoji and places the icon immediately before the time in each entry. The `footer.txt` file is appended to each reminder to explain emoji meanings.
- Template placeholders: the template `entry.tmpl` supports {TIME}, {SYSTEM}, {ALLY}, {DAY} and {NOTE} (if present). If the template doesn't include {NOTE}, the emoji will be prepended before the time automatically.
- Tests & CI: unit tests were added (tests for Rank, AllyMgr, and Zone) and a GitHub Actions workflow is included to run them.

What it does
-----------
- Reads `alliances.csv` and `zones.csv` from the project root.
- Filters zones by alliances that will defend (alliance statuses include: ally, us, neutral, enemy — unknown alliances are treated as non-defending by default).
- Renders `entry.tmpl` for each defense and writes `reminder_<weekday>.txt` files grouped by the local weekday for each zone.

Requirements
------------
- Python 3.9+ (the stdlib `zoneinfo` module is used for timezone/DST support). CI runs on Python 3.11.

Files the script expects
------------------------
- `alliances.csv` — header: `alliance,status` (status values: ally/us/neutral/enemy)
- `zones.csv` — headers include: `time,system,rank,alliance` and may include optional `tz` and `note` columns. `time` values are weekly UTC times such as `monday 01:00 UTC`, `friday 11am UTC`, or `wednesday 18:00 UTC`.
- `entry.tmpl` — single-file template using placeholders: {TIME}, {SYSTEM}, {ALLY}, {DAY}, {NOTE}
- `footer.txt` — optional file appended to each generated reminder for legends/notes

Quick start
-----------
1. Ensure you have Python 3.9+ installed.
2. Place or edit the CSV/template/footer files in the project root.
3. Run:

```bash
python3 main.py
```

After running, files named `reminder_<Weekday>.txt` (for example `reminder_Friday.txt`) will be created or overwritten.

Sample inputs
-------------
alliances.csv (sample):

```
alliance,status
BOIM,us
TEND,neutral
KHAN,ally
```

zones.csv (sample with tz and note):

```
time,system,rank,alliance,tz,note
monday 01:00 UTC,Weyland,3,BOIM,America/New_York,DEFENSE
friday 11:00 UTC,New Eden,2,TEND,Europe/Berlin,DEFENSE
wednesday 18:00 UTC,Alpha Centauri,2*,KHAN,America/Los_Angeles,DEFENSE
```

entry.tmpl (example):

```
{NOTE} {TIME} -- {SYSTEM} ({ALLY})
```

Behavior notes
--------------
- The script interprets `time` as a weekly recurring UTC time (weekday + time). It computes the next occurrence relative to the current time, then converts that UTC instant into the local zone (if provided) so that displayed times reflect DST correctly.
- If the `tz` column is missing for a zone, the script uses a region fallback mapping in `main.py`. Prefer an explicit IANA timezone per row for predictable DST behavior.

Testing and CI
--------------
- Unit tests are in the `tests/` directory. To run locally:

```bash
python -m unittest discover -v tests
```

- A GitHub Actions workflow is included at `.github/workflows/python-tests.yml` to run the tests on push/PR.

Placeholders and template rules
------------------------------
- {TIME} — local time formatted via Discord timestamp token (e.g. `<t:...:t>`), computed from the next UTC occurrence.
- {SYSTEM} — system name from `zones.csv`.
- {ALLY} — alliance short name from `zones.csv`.
- {DAY} — bilingual weekday header (English/Spanish) used when generating reminder file headers.
- {NOTE} — mapped emoji or raw `note` text; if the template omits {NOTE} the script will prepend the emoji before {TIME} automatically.

Next improvements (planned)
--------------------------
- Replace remaining `assert` checks with explicit error handling and friendly messages.
- Add an argparse-based CLI to pass alternate input file paths, a `--reference-date` for DST testing, and region overrides.
- Add DST-boundary unit tests to prove behavior around clock-change days.

License
-------
MIT

Note keywords and emoji (editable legend)
---------------------------------------
The project provides a set of canonical `note` keywords which are mapped to emoji and used in the generated reminders. For non-technical maintainers the easiest way to update the mapping is to edit `footer.txt` directly on GitHub. `footer.txt` is the editable legend and should contain one mapping per line in this format:

```
{emoji} = KEY | english description / spanish description
```

Example:

```
:shield: = DEFENSE | defense / defensa
:tropical_drink: = NO RISK | no risk / sin riesgo
```

Rules and behavior:

- The left side is the emoji shortcode (for example `:shield:`). The right side must start with the canonical KEY (uppercase, spaces allowed) which is used in CSV `note` cells. After a pipe (`|`) add a short English/Spanish description that will be shown in the footer legend.
- When the script runs, it will parse `footer.txt` and use those KEY→emoji mappings. That means non-technical users can simply edit `footer.txt` in the repo to add or change mappings and then commit — the workflow will pick them up and generate reminders accordingly.
- If `footer.txt` is missing or malformed, the script will generate a default `footer.txt` from the canonical map so there's a clear starting point for edits.
- If you prefer a single source-of-truth file in another format (JSON/YAML), we can switch to `notes.json`/`notes.yml` instead, but `footer.txt` keeps things simple for quick GitHub edits.

Usage notes (CSV/template):

- To use a keyword, add a `note` column to `zones.csv` and place the KEY (for example `DEFENSE`) in the row for that zone. The script matches keys case-insensitively and replaces them with the corresponding emoji in the reminder output.
- If `entry.tmpl` contains a `{NOTE}` placeholder the mapped emoji (or raw note text) will substitute there. If `{NOTE}` is not present the script will place the emoji immediately before the `{TIME}` token so the icon appears inline with the time.
- You may also provide an emoji shortcode directly (for example `:shield:`) in the `note` cell; the script will leave it as-is.
- Unknown `note` keys (not present in `footer.txt`) are printed verbatim inside square brackets before the time unless they look like an emoji shortcode (contain a `:`), in which case they are output unchanged.

If you want me to change the workflow to write a generated footer only when a `--sync` flag is passed (so it never overwrites manual edits), or to use a JSON/YAML file instead of `footer.txt`, tell me which you prefer and I will implement it.

