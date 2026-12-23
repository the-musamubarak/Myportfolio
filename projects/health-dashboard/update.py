"""Fetch WHO's figures for Nigeria and save the small file that the health dashboard reads.

Usage (from the repository's main folder):  python projects/health-dashboard/update.py
Uses only Python's standard library. If anything looks wrong it stops, and the saved file is kept.
"""
import csv
import email.utils
import io
import json
import urllib.request
from collections import defaultdict
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "assets/data/health.json"
PACKAGE = "https://data.humdata.org/api/3/action/package_show?id=who-data-for-nga"
COVID = "https://srhdpeuwpubsa.blob.core.windows.net/whdh/COVID/WHO-COVID-19-global-daily-data.csv"
SERIES = {
    "life": "WHOSIS_000001",
    "healthy": "WHOSIS_000002",
    "under5": "MDG_0000000007",
    "infant": "MDG_0000000001",
    "newborn": "WHOSIS_000003",
    "pocket": "GHED_OOPSCHE_SHA2011",
    "budget": "GHED_GGHE-DGGE_SHA2011",
    "malariaRate": "MALARIA_EST_INCIDENCE",
    "malariaDeathRate": "MALARIA_EST_MORTALITY",
    "malariaConfirmed": "MALARIA_CONF_CASES",
    "malariaPresumed": "MALARIA_PRES_CASES",
    "nets": "MALARIA_ITN_DISTRIBUTED",
    "measles1": "WHS8_110",
    "measles2": "MCV2",
    "dtp1": "VACCINECOVERAGE_DTP1",
    "bcg": "WHS4_543",
    "measlesCases": "WHS3_62",
    "tbCoverage": "TB_1",
    "tbFound": "TB_c_newinc",
    "tbEstimate": "TB_e_inc_num",
}


def get(url):
    with urllib.request.urlopen(url, timeout=120) as reply:
        return reply.read(), reply.headers


def yearly(rows, code):
    """One value a year: the national figure for both sexes."""
    groups = defaultdict(lambda: defaultdict(list))
    for r in rows:
        if r["GHO (CODE)"] == code and r["Numeric"]:
            groups[int(r["YEAR (DISPLAY)"])][r["DIMENSION (CODE)"]].append(float(r["Numeric"]))
    out = {}
    for year, g in sorted(groups.items()):
        if year < 2000:
            continue
        values = sorted(set(g.get("SEX_BTSX") or g.get("") or []))
        if len(values) > 1:
            # The file also holds unlabelled wealth groups. The national figure lies between girls and boys.
            girls, boys = g["SEX_FMLE"][0], g["SEX_MLE"][0]
            values = [v for v in values if min(girls, boys) <= v <= max(girls, boys)]
        if len(values) != 1:
            raise SystemExit(f"{code} {year}: expected one national figure, found {values}")
        out[year] = round(values[0], 3)
    return out


def covid():
    raw, headers = get(COVID)
    cases, deaths, countries = {}, {}, defaultdict(set)
    last = None
    for r in csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))):
        month = r["Date_reported"][:7]
        if r["New_cases"]:
            countries[month].add(r["Country"])
        if r["Country_code"] == "NG":
            cases.setdefault(month, None)
            deaths.setdefault(month, None)
            if r["New_cases"]:
                cases[month] = (cases[month] or 0) + int(float(r["New_cases"]))
                last = r["Date_reported"]
            if r["New_deaths"]:
                deaths[month] = (deaths[month] or 0) + int(float(r["New_deaths"]))
    updated = email.utils.parsedate_to_datetime(headers["Last-Modified"]).date().isoformat()
    # The newest month is still filling up, so it is left out.
    months = sorted(cases)[:-1]
    return {
        "updated": updated,
        "lastReport": last,
        "cases": {m: cases[m] for m in months},
        "deaths": {m: deaths[m] for m in months},
        "countries": {m: len(countries[m]) for m in months},
    }


package = json.loads(get(PACKAGE)[0])["result"]
url = next(r["url"] for r in package["resources"] if r["name"] == "All Health Indicators for Nigeria")
rows = list(csv.DictReader(io.StringIO(get(url)[0].decode("utf-8-sig"))))
new = {
    "updated": package["last_modified"][:10],
    "series": {name: yearly(rows, code) for name, code in SERIES.items()},
    "covid": covid(),
}

old = json.loads(OUT.read_text()) if OUT.exists() else {"series": {}}
for name, values in new["series"].items():
    before = old["series"].get(name, {})
    if not values or (before and (max(values) < max(map(int, before)) or len(values) < len(before))):
        raise SystemExit(f"{name}: WHO's file now has less data than the saved copy. Nothing was changed.")
if new["covid"]["lastReport"] is None or len(new["covid"]["cases"]) < 80:
    raise SystemExit("COVID file is incomplete. Nothing was changed.")

OUT.write_text(json.dumps(new, separators=(",", ":")) + "\n")
print("Saved", OUT.name, "| health", new["updated"], "| COVID", new["covid"]["updated"])
