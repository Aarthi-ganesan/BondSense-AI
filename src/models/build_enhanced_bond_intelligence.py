
import pandas as pd

# Load existing bond intelligence
intelligence = pd.read_csv(
    "data/processed/bond_intelligence.csv"
)

# Load ML predictions
predictions = pd.read_csv(
    "data/processed/bond_liquidity_predictions.csv"
)

# Clean ISIN values
intelligence["ISIN"] = intelligence["ISIN"].astype(str).str.strip()
predictions["ISIN"] = predictions["ISIN"].astype(str).str.strip()

# Select prediction columns
prediction_columns = [
    "ISIN",
    "predicted_active_days_next_30",
    "predicted_activity",
    "prediction_date"
]

predictions = predictions[prediction_columns]

# Merge existing intelligence with ML predictions
enhanced = intelligence.merge(
    predictions,
    on="ISIN",
    how="left",
    validate="one_to_one"
)

# Save enhanced dataset
enhanced.to_csv(
    "data/processed/enhanced_bond_intelligence.csv",
    index=False
)

print("ENHANCED BOND INTELLIGENCE")
print("-------------------------------")
print("Total bonds:", len(enhanced))
print(
    "Bonds with predictions:",
    enhanced["predicted_active_days_next_30"].notna().sum()
)
print(
    "Missing predictions:",
    enhanced["predicted_active_days_next_30"].isna().sum()
)

print("\nSample:")
print(
    enhanced[
        [
            "ISIN",
            "liquidity_class",
            "predicted_active_days_next_30",
            "predicted_activity"
        ]
    ].head(5).to_string(index=False)
)

print("\nSaved: data/processed/enhanced_bond_intelligence.csv")
