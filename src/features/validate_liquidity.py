
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]

INPUT_PATH = (
    BASE_DIR / "data/processed/bond_liquidity_results.csv"
)

df = pd.read_csv(INPUT_PATH)

print("\n--- LIQUIDITY SCORE VALIDATION ---")

# 1. Check score range
print("\nScore range:")
print("Minimum:", df["liquidity_score"].min())
print("Maximum:", df["liquidity_score"].max())

# 2. Check missing values
print("\nMissing values in important columns:")
columns = [
    "liquidity_score",
    "liquidity_class",
    "days_since_last_trade",
    "total_trades",
    "total_traded_value"
]
print(df[columns].isnull().sum())

# 3. Check invalid recency
print("\nNegative days since last trade:")
print((df["days_since_last_trade"] < 0).sum())

# 4. Check duplicate bonds
print("\nDuplicate ISINs:")
print(df["ISIN"].duplicated().sum())

# 5. Check score and class consistency
print("\nScore-class consistency:")

invalid_classes = df[
    ((df["liquidity_score"] >= 70) &
     (df["liquidity_class"] != "Highly Liquid")) |
    ((df["liquidity_score"] >= 40) &
     (df["liquidity_score"] < 70) &
     (df["liquidity_class"] != "Moderately Liquid")) |
    ((df["liquidity_score"] < 40) &
     (df["liquidity_class"] != "Low Liquidity"))
]

print("Inconsistent classifications:", len(invalid_classes))

print("\nValidation completed.")
