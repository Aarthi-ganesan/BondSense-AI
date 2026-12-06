import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]

DATA_PATH = BASE_DIR / "data/processed/bond_trades_merged.csv"

df = pd.read_csv(DATA_PATH)

print("Dataset shape:", df.shape)

print("\nColumn names:")
print(df.columns.tolist())

print("\nData types:")
print(df.dtypes)

print("\nTrade date range:")
print("Earliest:", df["Trade Date"].min())
print("Latest:", df["Trade Date"].max())

print("\nUnique issuers:", df["Issuer"].nunique())
print("Unique bonds:", df["ISIN"].nunique())

print("\nPrice statistics:")
print(df["Weighted Average Price (Rs.)"].describe())

print("\nYield statistics:")
print(df["Weighted Average Yield (%)"].describe())

print("\nMissing values:")
print(df.isnull().sum().sort_values(ascending=False).head(10))