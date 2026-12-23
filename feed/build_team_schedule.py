#!/usr/bin/env python3
import json, os
from datetime import datetime, timezone

GAMES_PATH = "/home/stevesavan/wjc-feed/games.json"
OUT_PATH = "/home/stevesavan/wjc-feed/teams.json"

def main():
    with open(GAMES_PATH, encoding="utf-8") as f:
        games = json.load(f).get("cards", [])
    teams = {}
    for g in games:
        for code in (g.get("away_logo"), g.get("home_logo")):
            if not code:
                continue
            teams.setdefault(code, []).append(g)
    for code in teams:
        teams[code].sort(key=lambda c: (c.get("iso", ""), c.get("time", "")))
    out = {"teams": teams, "updated": datetime.now(timezone.utc).isoformat()}
    tmp_path = str(OUT_PATH) + ".tmp"
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    os.replace(tmp_path, OUT_PATH)
    print("Wrote team schedules for %d teams to %s" % (len(teams), OUT_PATH))

if __name__ == "__main__":
    main()
