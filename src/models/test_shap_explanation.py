
import joblib
import pandas as pd
import shap

# 1. Load the saved ML pipeline
model = joblib.load("models/random_forest_liquidity.joblib")

# 2. Load the training dataset
df = pd.read_csv("data/processed/bond_liquidity_training.csv")

# 3. Select the model input features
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

# 4. Select a small background sample
background = df[feature_columns].sample(
    n=min(100, len(df)),
    random_state=42
)

# 5. Select one bond to explain
bond = df[feature_columns].iloc[[0]]

# 6. Access the Random Forest inside the pipeline
imputer = model.named_steps["imputer"]
regressor = model.named_steps["regressor"]

# 7. Apply the same preprocessing used during training
background_processed = pd.DataFrame(
    imputer.transform(background),
    columns=feature_columns
)

bond_processed = pd.DataFrame(
    imputer.transform(bond),
    columns=feature_columns
)

# 8. Create the SHAP explainer
explainer = shap.TreeExplainer(
    regressor,
    data=background_processed
)

# 9. Calculate SHAP values
shap_values = explainer(bond_processed)

# 10. Display feature contributions
importance = pd.DataFrame({
    "Feature": feature_columns,
    "SHAP Value": shap_values.values[0]
})

importance["Absolute Impact"] = importance["SHAP Value"].abs()

importance = importance.sort_values(
    by="Absolute Impact",
    ascending=False
)

print("\nSHAP EXPLANATION")
print("----------------------------")
print(importance.to_string(index=False))

print("\nBASE VALUE:", shap_values.base_values[0])
print(
    "MODEL PREDICTION:",
    regressor.predict(bond_processed.to_numpy())[0]
)
