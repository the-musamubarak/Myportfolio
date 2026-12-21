"""Save a backup copy of the dashboard's data, used when the live services cannot be reached.

Usage (from the repository's main folder):  python projects/economy-dashboard/snapshot.py
"""
import datetime
import json
import re
import urllib.request
from pathlib import Path

root = Path(__file__).resolve().parents[2]
script = (root / "assets/js/economy.js").read_text()
WORLD_BANK = re.search(r"var WORLD_BANK = '([^']+)'", script)[1]
RATES = re.search(r"var RATES = '([^']+)'", script)[1]
codes = ";".join(re.findall(r"^    '([A-Z0-9.]+)':", script, re.M))


def get(url):
    with urllib.request.urlopen(url, timeout=60) as reply:
        return json.load(reply)


info, rows = get(WORLD_BANK.replace("{codes}", codes))
data = {}
for row in rows:
    if row["value"] is not None:
        years = data.setdefault(row["indicator"]["id"], {}).setdefault(row["countryiso3code"], {})
        years[row["date"]] = float(f"{row['value']:.6g}")

rates = get(RATES)
out = {
    "saved": datetime.date.today().isoformat(),
    "updated": info["lastupdated"],
    "data": data,
    "rates": {c: rates["rates"][c] for c in ("NGN", "GHS", "KES", "ZAR", "EGP")},
    "ratesTime": rates["time_last_update_unix"],
}
(root / "assets/data/economy.json").write_text(json.dumps(out, separators=(",", ":")))
print("Saved", len(rows), "World Bank rows, updated", info["lastupdated"])
