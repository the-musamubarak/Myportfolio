"""Step 3. Run every query in analysis.sql, save the results and the website's data file."""
import json
import re
import sqlite3
from pathlib import Path

here = Path(__file__).parent
parts = re.split(r"-- name: (\w+)\n", (here / "analysis.sql").read_text())[1:]
queries = dict(zip(parts[::2], parts[1::2]))

db = sqlite3.connect("food.db")
db.row_factory = sqlite3.Row
result = {name: [dict(r) for r in db.execute(sql)] for name, sql in queries.items()}

months = sorted({r["month"] for r in result["coverage"]})
foods = {}
for food, unit in db.execute("SELECT DISTINCT food, unit FROM prices ORDER BY food"):
    foods[food] = {"unit": unit, "series": {}, "change": {}, "markets": []}
for r in result["monthly"]:
    line = foods[r["food"]]["series"].setdefault(r["state"], [None] * len(months))
    line[months.index(r["month"])] = round(r["price"])
latest = max(r["year"] for r in result["matched"])
for r in result["matched"]:
    if r["year"] == latest:
        foods[r["food"]]["change"][r["state"]] = round(r["change_pct"])
for r in result["markets"]:
    foods[r["food"]]["markets"].append([r["market"], r["state"], round(r["price"])])

site = here.parent.parent / "assets" / "data"
site.mkdir(parents=True, exist_ok=True)
(site / "food-prices.json").write_text(json.dumps({"months": months, "foods": foods}, separators=(",", ":")))

for name in ("harvest", "matched"):
    print(f"\n{name}")
    for r in result[name]:
        print("  ", {k: round(v, 1) if isinstance(v, float) else v for k, v in r.items()})
