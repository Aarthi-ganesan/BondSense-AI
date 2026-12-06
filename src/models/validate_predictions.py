
import pandas as pd

file_path = "data/processed/bond_liquidity_predictions.csv"

df = pd.read_csv(file_path)

prediction_col = "predicted_active_days_next_30"

print("PREDICTION DATA VALIDATION")
print("=" * 40)

# 1. Dataset dimensions
print("\nDataset shape:", df.shape)

# 2. Check duplicate bonds
print("\nDuplicate ISINs:", df["ISIN"].duplicated().sum())

# 3. Check missing values
print("\nMissing values:")
print(df.isnull().sum())

# 4. Check prediction range
print("\nPrediction range:")
print("Minimum:", df[prediction_col].min())
print("Maximum:", df[prediction_col].max())

invalid_predictions = df[
    (df[prediction_col] < 0) |
    (df[prediction_col] > 30)
]

print("Invalid predictions:", len(invalid_predictions))

# 5. Check activity category consistency
def expected_category(days):
    if days >= 10:
        return "High Expected Activity"
    elif days >= 4:
        return "Moderate Expected Activity"
    return "Low Expected Activity"

df["expected_category"] = df[prediction_col].apply(
    expected_category
)

mismatches = df[
    df["predicted_activity"] != df["expected_category"]
]

print("\nCategory mismatches:", len(mismatches))

# 6. Prediction statistics
print("\nPrediction statistics:")
print(df[prediction_col].describe())

# 7. Distribution
print("\nActivity category distribution:")
print(df["predicted_activity"].value_counts())

# 8. Final validation result
if (
    df["ISIN"].duplicated().sum() == 0
    and df[prediction_col].notna().all()
    and len(invalid_predictions) == 0
    and len(mismatches) == 0
):
    print("\nVALIDATION PASSED")
else:
    print("\nVALIDATION NEEDS ATTENTION")
