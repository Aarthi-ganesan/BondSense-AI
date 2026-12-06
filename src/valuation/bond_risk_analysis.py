
import pandas as pd
import numpy as np
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]

INPUT_PATH = BASE_DIR / "data/processed/bond_features.csv"
OUTPUT_PATH = BASE_DIR / "data/processed/bond_risk_results.csv"

df = pd.read_csv(INPUT_PATH)

# 1. Price position relative to par value (100)
df["price_deviation_from_par"] = df["avg_price"] - 100

def classify_price(value):
    if pd.isna(value):
        return "Unknown"
    elif value > 100:
        return "Premium"
    elif value < 100:
        return "Discount"
    return "At Par"

df["price_position"] = df["avg_price"].apply(classify_price)

# 2. Yield indicators
def classify_yield(value):
    if pd.isna(value):
        return "Unavailable"
    elif value < 6:
        return "Below 6%"
    elif value < 8:
        return "6% to below 8%"
    elif value < 10:
        return "8% to below 10%"
    return "10% or above"

df["yield_band"] = df["avg_yield"].apply(classify_yield)

# 3. Maturity buckets
def classify_maturity(days):
    if pd.isna(days):
        return "Unknown"
    elif days < 0:
        return "Matured"
    elif days <= 365:
        return "Less than 1 year"
    elif days <= 1095:
        return "1 to 3 years"
    elif days <= 1825:
        return "3 to 5 years"
    elif days <= 3650:
        return "5 to 10 years"
    return "Above 10 years"

df["maturity_bucket"] = df["days_to_maturity"].apply(
    classify_maturity
)

# 4. Price volatility bands based on this dataset
volatility_33 = df["price_volatility"].quantile(0.33)
volatility_67 = df["price_volatility"].quantile(0.67)

def classify_volatility(value):
    if pd.isna(value):
        return "Unavailable"
    elif value <= volatility_33:
        return "Lower"
    elif value <= volatility_67:
        return "Medium"
    return "Higher"

df["price_volatility_band"] = df["price_volatility"].apply(
    classify_volatility
)

# 5. Create simple explanatory observations
def generate_observation(row):
    observations = []

    if row["price_position"] == "Premium":
        observations.append("Trading above par")
    elif row["price_position"] == "Discount":
        observations.append("Trading below par")

    if row["price_volatility_band"] == "Higher":
        observations.append("Higher observed price volatility")

    if row["maturity_bucket"] == "Less than 1 year":
        observations.append("Near maturity")

    if not observations:
        return "No flagged condition from selected indicators"

    return "; ".join(observations)

df["risk_observation"] = df.apply(
    generate_observation, axis=1
)

# Save results
df.to_csv(OUTPUT_PATH, index=False)

print("\nBOND RISK ANALYSIS COMPLETED")

print("\nPRICE POSITION DISTRIBUTION")
print(df["price_position"].value_counts())

print("\nYIELD BAND DISTRIBUTION")
print(df["yield_band"].value_counts())

print("\nMATURITY DISTRIBUTION")
print(df["maturity_bucket"].value_counts())

print("\nPRICE VOLATILITY DISTRIBUTION")
print(df["price_volatility_band"].value_counts())

print("\nSAMPLE RESULTS")
print(
    df[
        [
            "ISIN",
            "issuer",
            "avg_price",
            "avg_yield",
            "maturity_bucket",
            "price_volatility_band",
            "risk_observation"
        ]
    ].head(10).to_string(index=False)
)

print("\nSaved to:", OUTPUT_PATH)
