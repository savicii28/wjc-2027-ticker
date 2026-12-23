# WJC 2027 Ticker

A plugin for [LEDMatrix](https://github.com/ChuckBuilds/LEDMatrix) that
displays schedule, live scores, and standings for the 2027 IIHF World Junior
Championship (Edmonton & Red Deer, Alberta, Dec 26 2026 - Jan 5 2027).

## What's here

- `plugin/` -- the LEDMatrix plugin itself (`manifest.json`,
  `config_schema.json`, `manager.py`, `assets/`).
- `feed/` -- standalone scripts that pull schedule/standings data from
  TSN/Bell Media's public sports API (`next-gen.sports.bellmedia.ca`) and
  write the JSON files the plugin reads. No scraping/Selenium needed.
- `core-patch/` -- an optional, recommended patch to LEDMatrix's own
  `src/display_controller.py` so per-mode "enabled" toggles take effect
  live instead of only after a service restart. See `core-patch/README.md`.

## Installing

1. Copy `plugin/` into your LEDMatrix install as
   `plugin-repos/wjc-2027-ticker/`.
2. Copy `feed/*.py` to e.g. `~/wjc-feed/` on the machine running LEDMatrix.
3. Add cron jobs to keep the feed files fresh:

       * * * * * /usr/bin/python3 ~/wjc-feed/build_games.py >> ~/wjc-feed/build_games.log 2>&1
       * * * * * /usr/bin/python3 ~/wjc-feed/build_team_schedule.py >> ~/wjc-feed/build_team_schedule.log 2>&1
       */5 * * * * /usr/bin/python3 ~/wjc-feed/build_standings.py >> ~/wjc-feed/build_standings.log 2>&1

4. Add a `wjc-2027-ticker` section to your LEDMatrix `config/config.json`
   with `enabled: true` and `cards_data_file` / `standings_data_file` /
   `standings_schedule_file` / `tsched_data_file` pointing at the JSON files
   the feed scripts above write (e.g. `~/wjc-feed/games.json`, etc).
5. (Recommended) apply `core-patch/display_controller.patch` -- see its
   README.
6. `sudo systemctl restart ledmatrix` (and `ledmatrix-web` too if you changed
   `config_schema.json`).

## Notes

- Group assignments (Group A: Finland, Germany, Slovakia, Sweden, USA;
  Group B: Canada, Czechia, Latvia, Norway, Switzerland) are hardcoded in
  `feed/build_standings.py` because Bell Media's own standings API mislabels
  them (still reflecting the prior year's grouping); confirmed against
  NHL.com's and dailyfaceoff.com's official schedule announcements, and
  cross-checked against the feed's own venue data (Group A plays at Marchant
  Crane Centrium in Red Deer, Group B at Rogers Place in Edmonton).
- Live in-game score/period rendering is implemented but has not yet been
  exercised against a real in-progress game, since the tournament starts
  Dec 26, 2026.
- Not affiliated with the IIHF, TSN, or Bell Media.
