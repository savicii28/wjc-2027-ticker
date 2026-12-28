#!/usr/bin/env python3
import json, os, urllib.request
from datetime import datetime, timezone

URL = ("https://next-gen.sports.bellmedia.ca/v2/standings/hockey/iihf_juniors/division"
       "?brand=tsn&lang=en&statsProvider=STATSCOM")
OUT_PATH = "/home/stevesavan/wjc-feed/standings.json"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"

# Bell Media's own division "name" field mislabels which teams are in which
# group (confirmed against NHL.com's and dailyfaceoff.com's official schedule
# announcements, and cross-checked against our own venue data from
# build_games.py: Marchant Crane Centrium = Group A, Rogers Place = Group B).
# So we key every team's real group here instead of trusting div.get("name").
REAL_GROUPS = {
    "FIN": "group_a", "GER": "group_a", "SVK": "group_a", "SWE": "group_a", "USA": "group_a",
    "CAN": "group_b", "CZE": "group_b", "LAT": "group_b", "NOR": "group_b", "SUI": "group_b",
}

def fetch(url):
    req = urllib.request.Request(url, headers={
        "User-Agent": UA, "Accept": "application/json",
        "Referer": "https://www.tsn.ca/world-juniors/standings",
    })
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.load(resp)

def main():
    data = fetch(URL)
    by_key = {}
    mismatches = []
    unknown_teams = []
    for div in data.get("divisionStandings", []):
        for cs in div.get("competitorStandings", []):
            comp = cs.get("competitor") or {}
            stats = cs.get("stats") or {}
            def val(k):
                try:
                    return int((stats.get(k) or {}).get("value", 0))
                except (TypeError, ValueError):
                    return 0
            rw, l, otw, otl = val("regulationWins"), val("losses"), val("overtimeWins"), val("overtimeLosses")
            api_pts = val("points")
            computed_pts = 3 * rw + 2 * otw + 1 * otl + 0 * l
            code = (comp.get("shortName") or comp.get("name") or "").strip()
            if computed_pts != api_pts:
                mismatches.append((code, computed_pts, api_pts))
            key = REAL_GROUPS.get(code.upper())
            if not key:
                unknown_teams.append(code)
                key = (div.get("name") or "").lower().replace(" ", "_")
            by_key.setdefault(key, []).append({
                "team": code,
                "rw": rw, "l": l, "otw": otw, "otl": otl,
                "pts": api_pts,
            })
    # Bell Media's API returns teams in whatever order it feels like --
    # sort each group by points (descending), then regulation wins, then
    # overtime wins, matching standard IIHF tiebreak order.
    for k in by_key:
        by_key[k].sort(key=lambda t: (-t["pts"], -t["rw"], -t["otw"]))
    divisions = [{"key": k, "teams": by_key[k]} for k in sorted(by_key.keys())]
    out = {"divisions": divisions, "updated": datetime.now(timezone.utc).isoformat()}
    tmp_path = str(OUT_PATH) + ".tmp"
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    os.replace(tmp_path, OUT_PATH)
    print("Wrote standings for %d divisions to %s" % (len(divisions), OUT_PATH))
    for d in divisions:
        print(" ", d["key"], "->", [(t["team"], "%d-%d-%d-%d" % (t["rw"], t["l"], t["otw"], t["otl"]), t["pts"]) for t in d["teams"]])
    if mismatches:
        print("WARNING: points mismatch vs IIHF formula (3/2/1/0):", mismatches)
    else:
        print("Points check OK: our 3/2/1/0 formula matches the API's own points for every team.")
    if unknown_teams:
        print("WARNING: team codes not in REAL_GROUPS, fell back to Bell's own grouping:", unknown_teams)

if __name__ == "__main__":
    main()
