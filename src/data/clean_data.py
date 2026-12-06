import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]

INPUT_PATH = BASE_DIR / "data/processed/bond_trades_merged.csv"
OUTPUT_PATH = BASE_DIR / "data/processed/bond_trades_cleaned.csv"

df = pd.read_csv(INPUT_PATH, dtype=str)

# 1. Remove extra spaces
for col in df.select_dtypes(include="object").columns:
    df[col] = df[col].str.strip()

# 2. Convert date columns
date_columns = [
    "Settlement Date",
    "Trade Date",
    "Issue Date",
    "Maturity Date",
    "Next Coupon Date",
    "Last Trade Date"
]

for col in date_columns:
    df[col] = pd.to_datetime(
        df[col],
        format="%d-%b-%Y",
        errors="coerce"
    )

# 3. Convert numeric columns
numeric_columns = [
    "Quantity",
    "Nominal Value",
    "Weighted Average Price (Rs.)",
    "Weighted Average Yield (%)",
    "Face Value",
    "Last trade price",
    "Last Trade Value (Rs.in Lakhs)",
    "Last Trade Yield",
    "Weighted Average Price",
    "Weighted Average Yield",
    "Traded Value (Rs. In Crores)"
]

for col in numeric_columns:
    df[col] = pd.to_numeric(
        df[col].str.replace(",", "", regex=False),
        errors="coerce"
    )

# 4. Check dates
print("\nTRADE DATE RANGE")
print("Earliest:", df["Trade Date"].min())
print("Latest:", df["Trade Date"].max())

# 5. Check numerical values
print("\nNUMERIC DATA TYPES")
print(df[numeric_columns].dtypes)

# 6. Check missing values
print("\nMISSING VALUES")
print(df.isnull().sum().sort_values(ascending=False).head(15))

# 7. Check price outliers
print("\nPRICE SUMMARY")
print(df["Weighted Average Price (Rs.)"].describe())

# 8. Save cleaned dataset
OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(OUTPUT_PATH, index=False)

print("\nCleaned dataset saved:", OUTPUT_PATH)
print("Final shape:", df.shape)