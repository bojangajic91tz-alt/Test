"""Stores the average diesel price in Germany in diesel.json. Source: benzinpreis-aktuell.de (MTS-K)."""
import json, re, sys, time, urllib.request
from pathlib import Path

URL = "https://www.benzinpreis-aktuell.de/api.v2.php?data=nationwide"
FILE = Path(sys.argv[1] if len(sys.argv) > 1 else "diesel.json")


def read():
    for attempt in range(3):
        try:
            with urllib.request.urlopen(URL, timeout=20) as r:
                return json.load(r)
        except Exception as e:
            error = e
            time.sleep(10 * attempt)
    raise SystemExit(f"Source not reachable: {error}")


d = read()
price, stamp = float(d["diesel"]), d["date"]
if not (0.5 < price < 5) or not re.fullmatch(r"\d{4}-\d\d-\d\d \d\d:\d\d:\d\d", stamp):
    raise SystemExit(f"Unexpected answer: {d}")
data = json.loads(FILE.read_text()) if FILE.exists() else {"source": "benzinpreis-aktuell.de (MTS-K)", "days": {}}
stamp = stamp.replace(" ", "T")
if data.get("latest", {}).get("t") == stamp:
    raise SystemExit(0)
data["latest"] = {"p": price, "t": stamp}
day = data["days"].setdefault(stamp[:10], {"avg": 0, "n": 0})
day["avg"] = round((day["avg"] * day["n"] + price) / (day["n"] + 1), 5)
day["n"] += 1
data["days"] = dict(sorted(data["days"].items())[-400:])
FILE.write_text(json.dumps(data, indent=1) + "\n")
print(stamp, price)
