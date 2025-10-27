stfc-takeovers
================

Small utility to generate Discord-style takeover reminder files from CSV data.

What it does
-----------
- Reads `alliances.csv` and `zones.csv` from the project root.
- Filters zones by alliances that will defend.
- Renders `entry.tmpl` for each defense and writes `reminder_<weekday>.txt` files.

Quick start
-----------
1. Place the input files in the project root:
	- `alliances.csv` (header: `alliance,status`)
	- `zones.csv` (header: `time,system,rank,alliance`)
	- `entry.tmpl` (template that uses {TIME}, {SYSTEM}, {ALLY})

2. Run the script from the project root:

```bash
python3 main.py
```

Notes
-----
- Python 3.8+ is recommended. The project uses only the standard library by default.
- `main.py` currently calls `load_zones('na')` by default; times in `zones.csv` are parsed as UTC and adjusted by region offsets (see `zones/zones.py`).
- The code is permissive and uses `assert` for many runtime checks; invalid inputs may raise AssertionError.

Sample data
-----------
Example `alliances.csv` (header row included):

```
alliance,status
BOIM,us
TEND,neutral
KHAN,ally
```

Example `zones.csv` (header row included). `time` must match patterns like "monday 1pm UTC":

```
time,system,rank,alliance
monday 1pm UTC,Weyland,3,BOIM
friday 11am UTC,New Eden,2,TEND
wednesday 6pm UTC,Alpha Centauri,2*,KHAN
```

Example `entry.tmpl` contents (template placeholders):

```
Reminder: {SYSTEM} defensive takeover at {TIME} (reported ally: {ALLY})
```


License: MIT
