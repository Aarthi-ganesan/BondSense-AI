import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]

INPUT_PATH = BASE_DIR / "data/processed/bond_trades_cleaned.csv"
OUTPUT_PATH = BASE_DIR / "data/processed/bond_features.csv"

# Load cleaned data
df = pd.read_csv(INPUT_PATH)

df["Trade Date"] = pd.to_datetime(df["Trade Date"])

# Convert relevant columns to numeric
numeric_columns = [
    "Quantity",
    "Nominal Value",
    "Weighted Average Price (Rs.)",
    "Weighted Average Yield (%)"
]

for col in numeric_columns:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# Reference date: latest available trade date
reference_date = df["Trade Date"].max()

print("Reference date:", reference_date.date())

# Sort trades chronologically
df = df.sort_values("Trade Date")

# Aggregate trade-level data into bond-level features
features = df.groupby("ISIN").agg(
    issuer=("Issuer", "first"),
    security=("Security", "first"),
    maturity_date=("Maturity Date", "first"),
    face_value=("Face Value", "first"),

    total_trades=("Trade Date", "count"),
    active_trade_days=("Trade Date", "nunique"),

    total_quantity=("Quantity", "sum"),
    total_traded_value=("Nominal Value", "sum"),

    avg_price=("Weighted Average Price (Rs.)", "mean"),
    price_volatility=("Weighted Average Price (Rs.)", "std"),

    avg_yield=("Weighted Average Yield (%)", "mean"),
    yield_volatility=("Weighted Average Yield (%)", "std"),

    last_trade_date=("Trade Date", "max")
).reset_index()

# Calculate recency
features["days_since_last_trade"] = (
    reference_date - features["last_trade_date"]
).dt.days

# Calculate remaining maturity days
features["maturity_date"] = pd.to_datetime(
    features["maturity_date"], errors="coerce"
)

features["days_to_maturity"] = (
    features["maturity_date"] - reference_date
).dt.days

# Calculate percentile-based liquidity indicators
activity_score = features["active_trade_days"].rank(pct=True)
volume_score = features["total_traded_value"].rank(pct=True)

recency_score = (
    1 - features["days_since_last_trade"].rank(pct=True)
)

# Transparent heuristic score, not an ML prediction
features["liquidity_score"] = 100 * (
    0.40 * activity_score
    + 0.35 * volume_score
    + 0.25 * recency_score
)

# Save bond-level features
OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
features.to_csv(OUTPUT_PATH, index=False)

print("\nFEATURE ENGINEERING COMPLETED")
print("Number of bonds:", len(features))
print("Number of features:", len(features.columns))

print("\nTop 10 liquid bonds:")
print(
    features[
        ["ISIN", "issuer", "total_trades",
         "total_traded_value", "days_since_last_trade",
         "liquidity_score"]
    ]
    .sort_values("liquidity_score", ascending=False)
    .head(10)
    .to_string(index=False)
)

print("\nSaved to:", OUTPUT_PATH)