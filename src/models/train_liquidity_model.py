import os
import joblib
import pandas as pd

from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


# --------------------------------------------------
# 1. LOAD THE TRAINING DATASET
# --------------------------------------------------

df = pd.read_csv(
    "data/processed/bond_liquidity_training.csv"
)

df["observation_date"] = pd.to_datetime(
    df["observation_date"]
)

target = "active_days_next_30"

# --------------------------------------------------
# 2. CREATE CHRONOLOGICAL TRAIN/TEST SPLIT
# --------------------------------------------------

dates = sorted(df["observation_date"].unique())

split_index = int(len(dates) * 0.70)
cutoff_date = pd.Timestamp(dates[split_index])
test_start = cutoff_date + pd.Timedelta(days=30)

train = df[df["observation_date"] < cutoff_date].copy()
test = df[df["observation_date"] >= test_start].copy()

# --------------------------------------------------
# 3. SELECT MODEL FEATURES
# --------------------------------------------------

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

X_train = train[feature_columns]
y_train = train[target]

X_test = test[feature_columns]
y_test = test[target]

print("Training samples:", len(X_train))
print("Testing samples:", len(X_test))

# --------------------------------------------------
# 4. CREATE THE RANDOM FOREST PIPELINE
# --------------------------------------------------

model = Pipeline([
    (
        "imputer",
        SimpleImputer(strategy="median")
    ),
    (
        "regressor",
        RandomForestRegressor(
            n_estimators=150,
            max_depth=16,
            min_samples_leaf=5,
            random_state=42,
            n_jobs=-1
        )
    )
])

# --------------------------------------------------
# 5. TRAIN THE MODEL
# --------------------------------------------------

print("\nTraining Random Forest...")

model.fit(X_train, y_train)

print("Training completed!")

# --------------------------------------------------
# 6. GENERATE PREDICTIONS
# --------------------------------------------------

predictions = model.predict(X_test)

# Predictions represent days, so keep them
# within the valid 0-30 day range.
predictions = predictions.clip(0, 30)

# --------------------------------------------------
# 7. EVALUATE THE MODEL
# --------------------------------------------------

mae = mean_absolute_error(y_test, predictions)

rmse = mean_squared_error(
    y_test,
    predictions
) ** 0.5

r2 = r2_score(y_test, predictions)

# Baseline 1: predict zero for every bond
zero_baseline_mae = mean_absolute_error(
    y_test,
    [0] * len(y_test)
)

# Baseline 2: predict training average
mean_prediction = y_train.mean()

mean_baseline_mae = mean_absolute_error(
    y_test,
    [mean_prediction] * len(y_test)
)

print("\nMODEL PERFORMANCE")
print("--------------------------------")
print("Random Forest MAE:", round(mae, 4))
print("Random Forest RMSE:", round(rmse, 4))
print("Random Forest R2:", round(r2, 4))

print("\nBASELINE COMPARISON")
print("--------------------------------")
print("Zero baseline MAE:", round(zero_baseline_mae, 4))
print("Mean baseline MAE:", round(mean_baseline_mae, 4))

# --------------------------------------------------
# 8. FEATURE IMPORTANCE
# --------------------------------------------------

importance = model.named_steps[
    "regressor"
].feature_importances_

importance_df = pd.DataFrame({
    "Feature": feature_columns,
    "Importance": importance
}).sort_values(
    by="Importance",
    ascending=False
)

print("\nFEATURE IMPORTANCE")
print("--------------------------------")
print(importance_df.to_string(index=False))

# --------------------------------------------------
# 9. SAVE THE TRAINED MODEL
# --------------------------------------------------

os.makedirs("models", exist_ok=True)

joblib.dump(
    model,
    "models/random_forest_liquidity.joblib"
)

print("\nModel saved successfully!")
print("Location: models/random_forest_liquidity.joblib")