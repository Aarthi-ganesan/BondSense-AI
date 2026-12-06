import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]

HISTORICAL_PATH = BASE_DIR / "data/raw/historical_trades.csv"
MASTER_PATH = BASE_DIR / "data/raw/security_master.csv"
OUTPUT_PATH = BASE_DIR / "data/processed/bond_trades_merged.csv"

# Load datasets
historical = pd.read_csv(HISTORICAL_PATH, dtype=str)
master = pd.read_csv(MASTER_PATH, dtype=str, skiprows=5)

# Clean column names
historical.columns = historical.columns.str.strip()
master.columns = master.columns.str.strip()

# Standardize ISIN values
historical["ISIN"] = historical["ISIN"].str.strip().str.upper()
master["ISIN"] = master["ISIN"].str.strip().str.upper()

# Check for duplicate ISINs in master
duplicate_isins = master["ISIN"].duplicated().sum()

print("Duplicate ISINs in master:", duplicate_isins)

if duplicate_isins > 0:
    raise ValueError("Master contains duplicate ISINs. Inspect before merging.")

# Merge historical trades with security information
merged = pd.merge(
    historical,
    master,
    on="ISIN",
    how="inner",
    validate="many_to_one"
)

# Save processed dataset
OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
merged.to_csv(OUTPUT_PATH, index=False)

print("\nMERGE COMPLETED")
print("Merged dataset shape:", merged.shape)
print("Unique bonds:", merged["ISIN"].nunique())
print("Saved to:", OUTPUT_PATH)
print("\nSample merged records:")
print(merged[["ISIN", "Issuer", "Maturity Date",
              "Weighted Average Price (Rs.)"]].head())