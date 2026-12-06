
import pandas as pd
from pathlib import Path

# Project directory
BASE_DIR = Path(__file__).resolve().parents[2]

# Dataset paths
HISTORICAL_PATH = BASE_DIR / "data" / "raw" / "historical_trades.csv"
MASTER_PATH = BASE_DIR / "data" / "raw" / "security_master.csv"



def load_dataset(path, skiprows=0):
    """Load CSV while preserving identifiers such as ISIN."""

    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    try:
        df = pd.read_csv(
            path,
            dtype=str,
            encoding="utf-8-sig",
            skiprows=skiprows
        )
    except UnicodeDecodeError:
        df = pd.read_csv(
            path,
            dtype=str,
            encoding="latin1",
            skiprows=skiprows
        )

    df.columns = df.columns.str.strip()

    return df



def inspect_dataset(df, name):
    print("\n" + "=" * 60)
    print(f"DATASET: {name}")
    print("=" * 60)

    print("\nShape (rows, columns):")
    print(df.shape)

    print("\nColumn names:")
    print(df.columns.tolist())

    print("\nFirst 5 records:")
    print(df.head().to_string())

    print("\nMissing values:")
    print(df.isnull().sum())

    print("\nDuplicate rows:")
    print(df.duplicated().sum())

    print("\nData types:")
    print(df.dtypes)


def find_isin_column(df):
    """Identify an ISIN column without assuming its exact casing."""
    for col in df.columns:
        if col.strip().upper() == "ISIN":
            return col
    return None


def main():
    historical = load_dataset(HISTORICAL_PATH)
    master = load_dataset(MASTER_PATH,skiprows=5)

    inspect_dataset(historical, "Historical Trading Data")
    inspect_dataset(master, "Security Master")

    print("\n" + "=" * 60)
    print("ISIN MATCHING CHECK")
    print("=" * 60)

    hist_isin = find_isin_column(historical)
    master_isin = find_isin_column(master)

    if hist_isin and master_isin:
        hist_ids = set(historical[hist_isin].dropna().str.strip().str.upper())
        master_ids = set(master[master_isin].dropna().str.strip().str.upper())

        matched = hist_ids & master_ids

        print("Unique historical ISINs:", len(hist_ids))
        print("Unique master ISINs:", len(master_ids))
        print("Matching ISINs:", len(matched))
        print("Historical ISINs without master match:", len(hist_ids - master_ids))

    else:
        print("Could not find an ISIN column in both datasets.")
        print("Historical ISIN column:", hist_isin)
        print("Master ISIN column:", master_isin)
        print("We must inspect the security identifiers before merging.")


if __name__ == "__main__":
    main()
