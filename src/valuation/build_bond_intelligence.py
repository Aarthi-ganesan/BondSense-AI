
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]

LIQUIDITY_PATH = (
    BASE_DIR / "data/processed/bond_liquidity_results.csv"
)

RISK_PATH = (
    BASE_DIR / "data/processed/bond_risk_results.csv"
)

OUTPUT_PATH = (
    BASE_DIR / "data/processed/bond_intelligence.csv"
)

liquidity = pd.read_csv(LIQUIDITY_PATH)
risk = pd.read_csv(RISK_PATH)

# Select relevant columns from risk dataset
risk_columns = [
    "ISIN",
    "avg_price",
    "avg_yield",
    "maturity_bucket",
    "price_volatility",
    "price_volatility_band",
    "risk_observation"
]

risk = risk[risk_columns]

# Merge using ISIN
df = pd.merge(
    liquidity,
    risk,
    on="ISIN",
    how="inner",
    validate="one_to_one",
    suffixes=("_liquidity", "_risk")
)

# Generate overall bond profile
def generate_profile(row):
    liquidity_class = row["liquidity_class"]
    volatility = row["price_volatility_band"]
    maturity = row["maturity_bucket"]

    if liquidity_class == "Highly Liquid":
        profile = "High trading activity"
    elif liquidity_class == "Moderately Liquid":
        profile = "Moderate trading activity"
    else:
        profile = "Low trading activity"

    if volatility == "Higher":
        profile += "; Higher observed price volatility"

    if maturity == "Less than 1 year":
        profile += "; Near maturity"

    return profile

df["bond_profile"] = df.apply(
    generate_profile, axis=1
)

# Save consolidated output
df.to_csv(OUTPUT_PATH, index=False)

print("\nBOND INTELLIGENCE DATASET CREATED")

print("Total bonds:", len(df))
print("Unique ISINs:", df["ISIN"].nunique())

print("\nLiquidity distribution:")
print(df["liquidity_class"].value_counts())

print("\nSample bond intelligence:")
print(
    df[
        [
            "ISIN",
            "issuer",
            "liquidity_score",
            "liquidity_class",
            "avg_price_liquidity",
            "avg_yield_liquidity",
            "maturity_bucket",
            "price_volatility_band",
            "bond_profile"
        ]
    ].head(10).to_string(index=False)
)

print("\nSaved to:", OUTPUT_PATH)
