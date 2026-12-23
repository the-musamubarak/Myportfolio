"""Fetch survey figures for Nigeria's 36 states and the FCT and save the file that the dashboard map reads.

Usage (from the repository's main folder):  python projects/health-dashboard/update_states.py
Source: The DHS Program, through the Humanitarian Data Exchange. Published values are copied unchanged.
Uses only Python's standard library. If anything looks wrong it stops, and the saved file is kept.
"""
import csv
import io
import json
import urllib.request
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "assets/data/health-states.json"
PACKAGE = "https://data.humdata.org/api/3/action/package_show?id="
FIRST_YEAR = 2013  # the first survey with results for every state
ZONES = {
    "North Central": ["Benue", "FCT Abuja", "Kogi", "Kwara", "Nasarawa", "Niger", "Plateau"],
    "North East": ["Adamawa", "Bauchi", "Borno", "Gombe", "Taraba", "Yobe"],
    "North West": ["Jigawa", "Kaduna", "Kano", "Katsina", "Kebbi", "Sokoto", "Zamfara"],
    "South East": ["Abia", "Anambra", "Ebonyi", "Enugu", "Imo"],
    "South South": ["Akwa Ibom", "Bayelsa", "Cross River", "Delta", "Edo", "Rivers"],
    "South West": ["Ekiti", "Lagos", "Ogun", "Ondo", "Osun", "Oyo"],
}
STATES = sorted(s for group in ZONES.values() for s in group)
# short name used by the page: (file on HDX, the survey's own code)
MEASURES = {
    "malaria": ("Malaria Parasitemia", "ML_PMAL_C_MSY"),
    "netUse": ("Insecticide Treated Nets", "ML_NETC_C_ITN"),
    "netOwn": ("Insecticide Treated Nets", "ML_NETP_H_ITN"),
    "netAccess": ("Insecticide Treated Nets", "ML_ITNA_P_ACC"),
    "fullVaccine": ("Immunization", "CH_VACC_C_BAS"),
    "noVaccine": ("Immunization", "CH_VACC_C_NON"),
    "measles": ("Immunization", "CH_VACC_C_MSL"),
    "bcg": ("Immunization", "CH_VACC_C_BCG"),
    "dpt1": ("Immunization", "CH_VACC_C_DP1"),
    "dpt3": ("Immunization", "CH_VACC_C_DP3"),
    "polio3": ("Immunization", "CH_VACC_C_OP3"),
    "under5": ("Child Mortality Rates", "CM_ECMR_C_U5M"),
    "infant": ("Child Mortality Rates", "CM_ECMR_C_IMR"),
    "newborn": ("Child Mortality Rates", "CM_ECMR_C_NNR"),
    "stunted": ("Anthropometry", "CN_NUTS_C_HA2"),
    "wasted": ("Anthropometry", "CN_NUTS_C_WH2"),
    "anaemia": ("Anemia", "CN_ANMC_C_ANY"),
    "anaemiaMild": ("Anemia", "CN_ANMC_C_MLD"),
    "anaemiaModerate": ("Anemia", "CN_ANMC_C_MOD"),
    "anaemiaSevere": ("Anemia", "CN_ANMC_C_SEV"),
    "clinicVisits": ("MDGs", "RH_ANCN_W_N4P"),
    "facilityBirth": ("DHS Quickstats", "RH_DELP_C_DHF"),
    "skilledBirth": ("MDGs", "RH_DELA_C_SKP"),
    "noInsurance": ("Health Insurance", "AH_HINS_W_NON"),
    "water": ("COVID-19 Prevention", "WS_SRCE_P_IMP"),
    "toilet": ("COVID-19 Prevention", "WS_TLET_P_BAS"),
    "toiletShared": ("COVID-19 Prevention", "WS_TLET_P_LTD"),
    "toiletPoor": ("COVID-19 Prevention", "WS_TLET_P_NIM"),
    "toiletNone": ("COVID-19 Prevention", "WS_TLET_P_NFC"),
    "handwash": ("COVID-19 Prevention", "WS_HNDW_P_BAS"),
}


def package(name):
    with urllib.request.urlopen(PACKAGE + name, timeout=60) as reply:
        return json.load(reply)["result"]


def read(url):
    with urllib.request.urlopen(url, timeout=120) as reply:
        return list(csv.DictReader(io.StringIO(reply.read().decode("utf-8-sig"))))


def load(name):
    """Every row of the files we need, by survey code."""
    p = package(name)
    wanted = {f"{file} Data for Nigeria" for file, _ in MEASURES.values()}
    urls = [r["url"] for r in p["resources"] if r["name"] in wanted]
    if len(urls) != len(wanted):
        raise SystemExit(f"{name}: found {len(urls)} of {len(wanted)} files. Nothing was changed.")
    rows = defaultdict(list)
    with ThreadPoolExecutor(6) as pool:
        for table in pool.map(read, urls):
            for r in table:
                if r["Value"] and r["IsPreferred"] == "1" and int(r["SurveyYear"]) >= FIRST_YEAR:
                    rows[r["IndicatorId"]].append(r)
    return p["last_modified"][:10], rows


updated, local = load("dhs-subnational-data-for-nigeria")
_, national = load("dhs-data-for-nigeria")
places = ["Nigeria", *ZONES, *STATES]
measures = {}
for name, (_, code) in MEASURES.items():
    found = defaultdict(dict)
    for r in local[code]:
        found[r["SurveyYear"]][r["Location"].strip(". ")] = r
    for r in national[code]:
        if r["CharacteristicCategory"].startswith("Total"):
            found[r["SurveyYear"]]["Nigeria"] = r
    out = {}
    for year, by_place in sorted(found.items()):
        states = sum(s in by_place for s in STATES)
        if states < len(STATES) or "Nigeria" not in by_place:
            raise SystemExit(f"{name} {year}: {states} of 37 states, national figure {'Nigeria' in by_place}.")
        out[year] = {
            "v": [float(by_place[p]["Value"]) for p in places],
            # Fewer than 50 people asked: the survey itself warns that these are less certain.
            "few": [i for i, p in enumerate(places) if 0 < float(by_place[p]["DenominatorUnweighted"] or 0) < 50],
        }
    measures[name] = {"code": code, "years": out}

old = json.loads(OUT.read_text())["measures"] if OUT.exists() else {}
for name in MEASURES:
    if len(measures[name]["years"]) < max(1, len(old.get(name, {}).get("years", {}))):
        raise SystemExit(f"{name}: fewer surveys than in the saved copy. Nothing was changed.")

OUT.write_text(json.dumps({"updated": updated, "zones": ZONES, "places": places, "measures": measures}, separators=(",", ":")) + "\n")
print("Saved", OUT.name, "|", updated, "|", len(measures), "measures")
