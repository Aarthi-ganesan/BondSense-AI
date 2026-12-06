import pandas as pd

# 1. Load historical trading data
df = pd.read_csv("data/raw/historical_trades.csv")

# 2. Clean column names
df.columns = df.columns.str.strip()

# 3. Convert trade dates
df["Trade Date"] = pd.to_datetime(
    df["Trade Date"],
    format="%d-%b-%Y",
    errors="coerce"
)

# 4. Remove invalid records
df = df.dropna(subset=["ISIN", "Trade Date"])

# 5. Keep only unique bond trading dates
bond_dates = df[["ISIN", "Trade Date"]].drop_duplicates()

# 6. Find the first and last dates
start_date = bond_dates["Trade Date"].min()
end_date = bond_dates["Trade Date"].max()

print("\nDATASET OVERVIEW")
print("-------------------------")
print("Start date:", start_date.date())
print("End date:", end_date.date())

# 7. Identify possible observation dates
observation_dates = pd.date_range(
    start=start_date + pd.Timedelta(days=90),
    end=end_date - pd.Timedelta(days=30),
    freq="7D"
)

print("\nTRAINING WINDOW CHECK")
print("-------------------------")
print("Possible observation dates:", len(observation_dates))

# 8. Count bonds trading on each observation date's
# historical 90-day window
for date in observation_dates:
    history_start = date - pd.Timedelta(days=90)

    active_bonds = bond_dates[
        (bond_dates["Trade Date"] >= history_start)
        & (bond_dates["Trade Date"] < date)
    ]["ISIN"].nunique()

    print(date.date(), ":", active_bonds, "bonds with historical activity")