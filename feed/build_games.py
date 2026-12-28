#!/usr/bin/env python3
import json, os, urllib.request
from datetime import datetime, timezone

SCHEDULE_URL = ("https://next-gen.sports.bellmedia.ca/v2/schedule/sports/hockey/leagues/iihf_juniors"
                "?brand=tsn&grouping=2026-12-26&lang=en&nbDaysOrWeeksToShow=11")
OUT_PATH = "/home/stevesavan/wjc-feed/games.json"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"

def fetch(url):
    req = urllib.request.Request(url, headers={
        "User-Agent": UA, "Accept": "application/json",
        "Referer": "https://www.tsn.ca/world-juniors/scores",
    })
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.load(resp)

def derive_status(ev):
    s = str(ev.get("status") or "").strip()
    sl = s.lower()
    if "final" in sl:
        # formattedTime carries "Final (OT)" / "Final (SO)" for a game that
        # didn't end in regulation, just "Final" otherwise -- surface that
        # instead of always returning a bare "final" with no detail.
        ft = str(ev.get("formattedTime") or "").strip()
        if "(ot)" in ft.lower() or "(so)" in ft.lower():
            return "final", ft.upper()
        return "final", ""
    if not s or "pre-game" in sl:
        return "upcoming", ""
    # formattedTime already carries the real period+clock ("1st 14:27") for
    # a live game. The raw status field is just a generic state marker
    # ("In-Progress") with no period/clock detail -- that is what the card
    # was showing before this fix.
    period = str(ev.get("formattedTime") or "").strip() or s
    return "live", period

def load_team_divisions():
    try:
        with open("/home/stevesavan/wjc-feed/standings.json", encoding="utf-8") as f:
            standings = json.load(f)
    except Exception:
        return {}
    out = {}
    for div in standings.get("divisions", []):
        key = div.get("key")
        if not key:
            continue
        for t in div.get("teams", []):
            code = t.get("team")
            if code:
                out[code] = key
    return out

def main():
    team_div = load_team_divisions()
    data = fetch(SCHEDULE_URL)
    games, skipped = [], 0
    for iso, day_games in data.items():
        for g in day_games:
            ev = g.get("event") or {}
            top, bot = ev.get("top") or {}, ev.get("bottom") or {}
            away, home = top.get("shortName"), bot.get("shortName")
            if not away or not home or away == "TBD" or home == "TBD":
                skipped += 1
                continue
            date_gmt = ev.get("dateGMT")
            try:
                dt = datetime.fromisoformat(date_gmt) if date_gmt else None
            except ValueError:
                dt = None
            time_str = (ev.get("formattedTime") or "").replace(" ", "")
            y, m, d = iso.split("-")
            date_short = "%d/%d" % (int(m), int(d))
            status, period = derive_status(ev)
            divs = sorted({d for d in (team_div.get(away), team_div.get(home)) if d})
            games.append({
                "uid": "wjc2027-%s-%s-%s-%s" % (iso, away, home, g.get("eventId")),
                "status": status,
                "period": period,
                "divisions": divs,
                "away": away, "home": home,
                "away_logo": away.lower(), "home_logo": home.lower(),
                "away_tracked": True, "home_tracked": True,
                "away_score": top.get("score"), "home_score": bot.get("score"),
                "time": time_str, "date": date_short, "date_short": date_short, "iso": iso,
                "location": ev.get("venue"), "title": ev.get("title"),
            })
    out = {"cards": games, "updated": datetime.now(timezone.utc).isoformat()}
    tmp_path = str(OUT_PATH) + ".tmp"
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    os.replace(tmp_path, OUT_PATH)
    print("Wrote %d games (skipped %d TBD/bracket) to %s" % (len(games), skipped, OUT_PATH))

if __name__ == "__main__":
    main()
