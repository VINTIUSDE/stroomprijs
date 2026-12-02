#!/usr/bin/env python3
"""Haalt Nederlandse day-aheadprijzen (kwartier) op bij energy-charts en schrijft data/dagen.json."""
import json, os, sys, time, urllib.request
from datetime import datetime, date, timedelta
from zoneinfo import ZoneInfo

AMS = ZoneInfo("Europe/Amsterdam")
DAGEN_TERUG = 14
HIER = os.path.dirname(os.path.abspath(__file__))
MAP = os.path.join(HIER, "..", "data")
os.makedirs(MAP, exist_ok=True)

def haal(d: date):
    url = f"https://api.energy-charts.info/v2/price?bzn=NL&start={d}&end={d}"
    req = urllib.request.Request(url, headers={"User-Agent": "stroomprijs-nl (github pages)"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            raw = json.load(r)
    except Exception as e:
        print(f"{d}: niet beschikbaar ({e})")
        return None
    if raw.get("bidding_zone") != "NL" or raw.get("interval_minutes") != 15:
        return None
    pts = []
    for e in raw.get("data") or []:
        t = int(datetime.fromisoformat(e["timestamp"].replace("Z", "+00:00")).timestamp())
        p = e.get("values", {}).get("day_ahead_price")
        if not isinstance(p, (int, float)) or t % 900 or datetime.fromtimestamp(t, AMS).date() != d:
            return None
        if pts and pts[-1][0] + 900 != t:
            return None
        pts.append([t, round(p / 10, 4)])
    if len(pts) not in (92, 96, 100):
        return None
    if datetime.fromtimestamp(pts[0][0], AMS).strftime("%H:%M") != "00:00":
        return None
    return pts

vandaag = datetime.now(AMS).date()
gewenst = [vandaag + timedelta(days=k) for k in range(-DAGEN_TERUG, 2)]
gewijzigd = False
for d in gewenst:
    pad = os.path.join(MAP, f"{d}.json")
    if os.path.exists(pad):
        continue
    pts = haal(d)
    time.sleep(3)
    if pts:
        with open(pad, "w") as f:
            json.dump({"date": str(d), "points": pts}, f, separators=(",", ":"))
        print(f"{d}: opgeslagen ({len(pts)} kwartieren)")
        gewijzigd = True

oudste = str(vandaag - timedelta(days=DAGEN_TERUG))
for naam in os.listdir(MAP):
    if naam.endswith(".json") and naam[:10] < oudste and naam != "dagen.json":
        os.remove(os.path.join(MAP, naam)); gewijzigd = True

dagen = []
for naam in sorted(os.listdir(MAP)):
    if len(naam) == 15 and naam.endswith(".json"):
        with open(os.path.join(MAP, naam)) as f:
            dagen.append(json.load(f))
bundel = os.path.join(MAP, "dagen.json")
nieuw = json.dumps({"days": dagen}, separators=(",", ":"))
oud = open(bundel).read() if os.path.exists(bundel) else ""
if nieuw != oud:
    with open(bundel, "w") as f:
        f.write(nieuw)
    gewijzigd = True
print("gewijzigd" if gewijzigd else "niets nieuws")
