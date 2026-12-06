
import os
import joblib
import pandas as pd

# 1. Load historical trading data
df = pd.read_csv("data/raw/historical_trades.csv")

# Clean column names
df.columns = df.columns.str.strip()

# Convert dates
df["Trade Date"] = pd.to_datetime(
    df["Trade Date"], format="%d-%b-%Y", errors="coerce"
)

# Convert numeric columns
numeric_columns = [
    "Quantity",
    "Nominal Value",
    "Weighted Average Price (Rs.)",
    "Weighted Average Yield (%)"
]

for col in numeric_columns:
    df[col] = pd.to_numeric(
        df[col].astype(str).str.replace(",", "", regex=False),
        errors="coerce"
    )

# Remove rows without essential information
df = df.dropna(subset=["ISIN", "Trade Date"])

# 2. Identify the latest available trading date
prediction_date = df["Trade Date"].max()

print("Latest available trading date:", prediction_date.date())

# 3. Load the trained model
model = joblib.load("models/random_forest_liquidity.joblib")

# 4. Generate features for each bond
feature_rows = []

for isin, bond_data in df.groupby("ISIN"):

    bond_data = bond_data.sort_values("Trade Date")

    features = {"ISIN": isin}

    # Calculate activity features over 30, 60 and 90 days
    for days in [30, 60, 90]:

        start_date = prediction_date - pd.Timedelta(days=days)

        recent_data = bond_data[
            (bond_data["Trade Date"] > start_date) &
            (bond_data["Trade Date"] <= prediction_date)
        ]

        features[f"active_days_{days}"] = (
            recent_data["Trade Date"].nunique()
        )

        features[f"trade_records_{days}"] = len(recent_data)

    # Calculate average price and yield over 90 days
    start_90 = prediction_date - pd.Timedelta(days=90)

    recent_90 = bond_data[
        (bond_data["Trade Date"] > start_90) &
        (bond_data["Trade Date"] <= prediction_date)
    ]

    features["avg_price_90"] = (
        recent_90["Weighted Average Price (Rs.)"].mean()
    )

    features["avg_yield_90"] = (
        recent_90["Weighted Average Yield (%)"].mean()
    )

    features["total_quantity_90"] = (
        recent_90["Quantity"].sum()
    )

    features["total_nominal_value_90"] = (
        recent_90["Nominal Value"].sum()
    )

    feature_rows.append(features)

# 5. Create prediction dataframe
prediction_df = pd.DataFrame(feature_rows)

feature_columns = [
    "active_days_30",
    "trade_records_30",
    "active_days_60",
    "trade_records_60",
    "active_days_90",
    "trade_records_90",
    "avg_price_90",
    "avg_yield_90",
    "total_quantity_90",
    "total_nominal_value_90"
]

# 6. Predict active trading days in the next 30 days
predictions = model.predict(
    prediction_df[feature_columns]
)

prediction_df["predicted_active_days_next_30"] = (
    predictions.clip(0, 30).round(2)
)

prediction_df["prediction_date"] = prediction_date.date()

# 7. Add an understandable activity category
def classify_activity(days):
    if days >= 10:
        return "High Expected Activity"
    elif days >= 4:
        return "Moderate Expected Activity"
    else:
        return "Low Expected Activity"

prediction_df["predicted_activity"] = (
    prediction_df["predicted_active_days_next_30"]
    .apply(classify_activity)
)

# 8. Sort bonds by predicted activity
prediction_df = prediction_df.sort_values(
    "predicted_active_days_next_30",
    ascending=False
)

# 9. Save predictions
os.makedirs("data/processed", exist_ok=True)

output_path = "data/processed/bond_liquidity_predictions.csv"

prediction_df.to_csv(output_path, index=False)

# 10. Display results
print("\nPREDICTION SUMMARY")
print("------------------------------")

print("Total bonds:", len(prediction_df))

print("\nActivity category distribution:")
print(prediction_df["predicted_activity"].value_counts())

print("\nTop 10 bonds by predicted activity:")
print(
    prediction_df[
        ["ISIN", "predicted_active_days_next_30", "predicted_activity"]
    ].head(10).to_string(index=False)
)

print("\nPredictions saved successfully!")
print("Location:", output_path)
