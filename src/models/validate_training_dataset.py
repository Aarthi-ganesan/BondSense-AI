import pandas as pd

# 1. Load training dataset
df = pd.read_csv(
    "data/processed/bond_liquidity_training.csv"
)

df["observation_date"] = pd.to_datetime(
    df["observation_date"]
)

# 2. Display dataset information
print("\nDATASET INFORMATION")
print("--------------------------")
print("Shape:", df.shape)
print("Columns:", df.columns.tolist())

# 3. Check duplicate samples
print("\nDUPLICATE CHECK")
print("--------------------------")

duplicates = df.duplicated(
    subset=["ISIN", "observation_date"]
).sum()

print("Duplicate bond-date samples:", duplicates)

# 4. Check missing values
print("\nMISSING VALUES")
print("--------------------------")
print(df.isnull().sum())

# 5. Check target distribution
target = "active_days_next_30"

print("\nTARGET ANALYSIS")
print("--------------------------")
print(df[target].describe())

# 6. Create chronological split
dates = sorted(df["observation_date"].unique())

split_index = int(len(dates) * 0.70)
cutoff_date = pd.Timestamp(dates[split_index])

# Training observations must be at least
# 30 days before the test period.
test_start = cutoff_date + pd.Timedelta(days=30)

train = df[
    df["observation_date"] < cutoff_date
]

test = df[
    df["observation_date"] >= test_start
]

print("\nCHRONOLOGICAL SPLIT")
print("--------------------------")
print("Training cutoff:", cutoff_date.date())
print("Testing starts:", test_start.date())

print("Training samples:", len(train))
print("Testing samples:", len(test))

print(
    "Training observation dates:",
    train["observation_date"].nunique()
)

print(
    "Testing observation dates:",
    test["observation_date"].nunique()
)

# 7. Compare target distributions
print("\nTRAINING TARGET DISTRIBUTION")
print(train[target].describe())

print("\nTESTING TARGET DISTRIBUTION")
print(test[target].describe())

# 8. Baseline prediction
baseline_prediction = train[target].mean()

baseline_mae = (
    test[target] - baseline_prediction
).abs().mean()

print("\nBASELINE MODEL")
print("--------------------------")
print("Prediction for every bond:", round(baseline_prediction, 3))
print("Baseline MAE:", round(baseline_mae, 4))