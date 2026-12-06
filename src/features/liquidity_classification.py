import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]

INPUT_PATH = BASE_DIR / "data/processed/bond_features.csv"
OUTPUT_PATH = BASE_DIR / "data/processed/bond_liquidity_results.csv"

df = pd.read_csv(INPUT_PATH)

# Calculate the three individual score components
df["activity_component"] = (
    df["active_trade_days"].rank(pct=True) * 40
)

df["volume_component"] = (
    df["total_traded_value"].rank(pct=True) * 35
)

df["recency_component"] = (
    (1 - df["days_since_last_trade"].rank(pct=True)) * 25
)

# Calculate final score
df["liquidity_score"] = (
    df["activity_component"]
    + df["volume_component"]
    + df["recency_component"]
).round(2)

# Assign liquidity category
def classify_liquidity(score):
    if score >= 70:
        return "Highly Liquid"
    elif score >= 40:
        return "Moderately Liquid"
    else:
        return "Low Liquidity"

df["liquidity_class"] = df["liquidity_score"].apply(
    classify_liquidity
)

# Generate human-readable explanations
def explain_bond(row):
    reasons = []

    if row["activity_component"] >= 28:
        reasons.append("frequent trading activity")

    if row["volume_component"] >= 24.5:
        reasons.append("high traded value")

    if row["recency_component"] >= 17.5:
        reasons.append("recent trading activity")

    if not reasons:
        return "Relatively low trading activity, traded value, or recency."

    return "Supported by " + ", ".join(reasons) + "."

df["explanation"] = df.apply(explain_bond, axis=1)

# Save results
OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(OUTPUT_PATH, index=False)

# Display classification distribution
print("\nLIQUIDITY CLASSIFICATION DISTRIBUTION")
print(df["liquidity_class"].value_counts())

print("\nAVERAGE LIQUIDITY SCORE BY CLASS")
print(
    df.groupby("liquidity_class")["liquidity_score"]
    .mean()
    .round(2)
)

print("\nTOP 10 BONDS")
print(
    df[
        ["ISIN", "issuer", "liquidity_score",
         "liquidity_class", "explanation"]
    ]
    .sort_values("liquidity_score", ascending=False)
    .head(10)
    .to_string(index=False)
)

print("\nBOTTOM 10 BONDS")
print(
    df[
        ["ISIN", "issuer", "liquidity_score",
         "liquidity_class", "explanation"]
    ]
    .sort_values("liquidity_score")
    .head(10)
    .to_string(index=False)
)

print("\nSaved to:", OUTPUT_PATH)