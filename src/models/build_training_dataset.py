import pandas as pd

# --------------------------------------------------
# 1. LOAD AND CLEAN THE HISTORICAL DATA
# --------------------------------------------------

df = pd.read_csv("data/raw/historical_trades.csv")

# Remove extra spaces from column names
df.columns = df.columns.str.strip()

# Convert trade dates into datetime format
df["Trade Date"] = pd.to_datetime(
    df["Trade Date"],
    format="%d-%b-%Y",
    errors="coerce"
)

# Remove rows with missing bond IDs or dates
df = df.dropna(subset=["ISIN", "Trade Date"]).copy()

# Convert numerical columns
for column in ["Quantity", "Nominal Value",
               "Weighted Average Price (Rs.)",
               "Weighted Average Yield (%)"]:

    df[column] = pd.to_numeric(
        df[column].astype(str).str.replace(",", "", regex=False),
        errors="coerce"
    )

# --------------------------------------------------
# 2. REMOVE DUPLICATE BOND-DATE PAIRS FOR ACTIVITY
# --------------------------------------------------

bond_dates = df[["ISIN", "Trade Date"]].drop_duplicates()

start_date = bond_dates["Trade Date"].min()
end_date = bond_dates["Trade Date"].max()

# Observation dates are seven days apart.
# Keep only dates with a complete future 30-day window.
observation_dates = pd.date_range(
    start=start_date + pd.Timedelta(days=90),
    end=end_date - pd.Timedelta(days=30),
    freq="7D"
)

training_rows = []

# --------------------------------------------------
# 3. CREATE HISTORICAL SNAPSHOTS
# --------------------------------------------------

for date in observation_dates:

    history_90_start = date - pd.Timedelta(days=90)
    history_60_start = date - pd.Timedelta(days=60)
    history_30_start = date - pd.Timedelta(days=30)
    future_end = date + pd.Timedelta(days=30)

    # Only bonds already observed before this date
    known_bonds = bond_dates[
        bond_dates["Trade Date"] < date
    ]["ISIN"].unique()

    # Historical information: strictly before observation date
    history = df[
        (df["Trade Date"] >= history_90_start)
        & (df["Trade Date"] < date)
        & (df["ISIN"].isin(known_bonds))
    ]

    # Future information: used ONLY to create the target
    future = bond_dates[
        (bond_dates["Trade Date"] >= date)
        & (bond_dates["Trade Date"] < future_end)
        & (bond_dates["ISIN"].isin(known_bonds))
    ]

    # --------------------------------------------------
    # 4. CALCULATE HISTORICAL FEATURES
    # --------------------------------------------------

    hist_30 = history[
        history["Trade Date"] >= history_30_start
    ]

    hist_60 = history[
        history["Trade Date"] >= history_60_start
    ]

    features = pd.DataFrame({"ISIN": known_bonds})

    for label, period_data in [
        ("30", hist_30),
        ("60", hist_60),
        ("90", history)
    ]:

        grouped = period_data.groupby("ISIN").agg(
            **{
                f"active_days_{label}": ("Trade Date", "nunique"),
                f"trade_records_{label}": ("Trade Date", "size")
            }
        ).reset_index()

        features = features.merge(
            grouped,
            on="ISIN",
            how="left"
        )

    # Additional historical information over 90 days
    extra_features = history.groupby("ISIN").agg(
        avg_price_90=("Weighted Average Price (Rs.)", "mean"),
        avg_yield_90=("Weighted Average Yield (%)", "mean"),
        total_quantity_90=("Quantity", "sum"),
        total_nominal_value_90=("Nominal Value", "sum")
    ).reset_index()

    features = features.merge(
        extra_features,
        on="ISIN",
        how="left"
    )

    # Bonds with no trades in a period get zero activity
    activity_columns = [
        "active_days_30", "active_days_60", "active_days_90",
        "trade_records_30", "trade_records_60",
        "trade_records_90"
    ]

    features[activity_columns] = (
        features[activity_columns].fillna(0)
    )

    # --------------------------------------------------
    # 5. CREATE THE FUTURE TARGET
    # --------------------------------------------------

    target = future.groupby("ISIN").agg(
        active_days_next_30=("Trade Date", "nunique")
    ).reset_index()

    # Bonds without future trades receive a target of zero
    snapshot = features.merge(
        target,
        on="ISIN",
        how="left"
    )

    snapshot["active_days_next_30"] = (
        snapshot["active_days_next_30"].fillna(0)
    )

    snapshot["observation_date"] = date

    training_rows.append(snapshot)

    print(
        f"Processed {date.date()} | "
        f"Bonds: {len(snapshot)}"
    )

# --------------------------------------------------
# 6. COMBINE ALL SNAPSHOTS
# --------------------------------------------------

training_data = pd.concat(
    training_rows,
    ignore_index=True
)

# Save the generated training dataset
output_path = "data/processed/bond_liquidity_training.csv"

training_data.to_csv(output_path, index=False)

# --------------------------------------------------
# 7. DISPLAY DATASET SUMMARY
# --------------------------------------------------

print("\nTRAINING DATASET SUMMARY")
print("-------------------------------")
print("Total samples:", len(training_data))
print("Unique bonds:", training_data["ISIN"].nunique())
print("Observation dates:",
      training_data["observation_date"].nunique())

print("\nTARGET DISTRIBUTION")
print(training_data["active_days_next_30"].describe())

print(
    "\nPercentage with zero future trading days:",
    round(
        (training_data["active_days_next_30"] == 0).mean() * 100,
        2
    ),
    "%"
)

print("\nSaved to:", output_path)