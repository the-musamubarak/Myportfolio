"""Step 1. Turn the raw World Food Programme file into a clean SQLite table.

Usage:  python clean.py wfp_food_prices_nga.csv
"""
import sqlite3
import sys

import pandas as pd

# Food name in the raw file -> (unit in the raw file, amount in that unit, unit we report)
FOODS = {
    "Rice (local)": ("2.7 KG", 2.7, "kg"),
    "Rice (imported)": ("2.8 KG", 2.8, "kg"),
    "Maize flour": ("2.1 KG", 2.1, "kg"),
    "Sorghum": ("2.7 KG", 2.7, "kg"),
    "Millet": ("2.6 KG", 2.6, "kg"),
    "Beans (white)": ("2.5 KG", 2.5, "kg"),
    "Groundnuts": ("2.2 KG", 2.2, "kg"),
    "Yam": ("2.5 KG", 2.5, "kg"),
    "Onions": ("0.5 KG", 0.5, "kg"),
    "Tomatoes": ("0.5 KG", 0.5, "kg"),
    "Meat (beef)": ("KG", 1, "kg"),
    "Meat (goat)": ("KG", 1, "kg"),
    "Eggs": ("30 pcs", 1, "tray of 30"),
    "Oil (palm)": ("L", 1, "litre"),
    "Oil (vegetable)": ("L", 1, "litre"),
}

raw = pd.read_csv(sys.argv[1], low_memory=False)
raw["date"] = pd.to_datetime(raw["date"], errors="coerce")

# Keep one kind of price, in the two states that are still surveyed every year.
df = raw[
    raw["admin1"].isin(["Borno", "Yobe"])
    & (raw["pricetype"] == "Retail")
    & (raw["date"] >= "2019-01-01")
    & raw["commodity"].isin(list(FOODS))
].copy()
df = df[df["unit"] == df["commodity"].map(lambda c: FOODS[c][0])]

# Raw prices use odd market measures (2.7 kg, 0.5 kg). Convert so foods can be compared.
df["price"] = df["price"].astype(float) / df["commodity"].map(lambda c: FOODS[c][1])
df["unit"] = df["commodity"].map(lambda c: FOODS[c][2])
df["month"] = df["date"].dt.strftime("%Y-%m")

# Remove likely typing errors: more than 3 times above or below the middle price
# for that food in the same month.
middle = df.groupby(["commodity", "month"])["price"].transform("median")
bad = (df["price"] > 3 * middle) | (df["price"] < middle / 3)
clean = df[~bad]

out = clean[["month", "admin1", "market", "commodity", "unit", "price"]]
out.columns = ["month", "state", "market", "food", "unit", "price"]
with sqlite3.connect("food.db") as db:
    out.to_sql("prices", db, if_exists="replace", index=False)
out.round(2).to_csv("clean_prices.csv", index=False)

print(f"Raw rows: {len(raw):,}")
print(f"Kept for this question: {len(df):,}")
print(f"Removed as likely errors: {bad.sum():,} ({bad.mean():.1%})")
print(f"Clean rows: {len(out):,}, {out['market'].nunique()} markets, {out['month'].min()} to {out['month'].max()}")
