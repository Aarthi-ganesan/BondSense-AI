
import streamlit as st
import pandas as pd
import shap
import joblib
import matplotlib.pyplot as plt

st.set_page_config(
    page_title="Bond Intelligence | BondSense AI",
    page_icon="🔍",
    layout="wide"
)

st.title("🔍 Individual Bond Intelligence")
st.caption(
    "Explore historical trading behaviour, risk observations "
    "and machine-learning liquidity forecasts."
)

# Load unified dataset
@st.cache_data
def load_data():
    intelligence = pd.read_csv(
        "data/processed/enhanced_bond_intelligence.csv"
    )

    predictions = pd.read_csv(
        "data/processed/bond_liquidity_predictions.csv"
    )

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

    required_columns = ["ISIN"] + feature_columns

    intelligence = intelligence.merge(
        predictions[required_columns],
        on="ISIN",
        how="left"
    )

    return intelligence

df = load_data()

# Select bond
st.subheader("Select a Bond")

search_options = df["ISIN"].dropna().astype(str).tolist()

selected_isin = st.selectbox(
    "Search using ISIN",
    search_options
)

bond = df[df["ISIN"] == selected_isin].iloc[0]

st.divider()

# Basic bond information
st.subheader("Bond Overview")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Issuer",
    str(bond.get("issuer", "Not available"))
)

col2.metric(
    "Historical Liquidity",
    str(bond.get("liquidity_class", "Not available"))
)

col3.metric(
    "Expected Activity",
    str(bond.get("predicted_activity", "Not available"))
)

st.divider()

# ML forecast
st.subheader("AI Liquidity Forecast")

predicted_days = bond.get(
    "predicted_active_days_next_30"
)

if pd.notna(predicted_days):
    st.metric(
        "Predicted Active Trading Days",
        f"{predicted_days:.2f} / 30 days"
    )

    st.progress(
        min(max(float(predicted_days) / 30, 0), 1)
    )

    st.caption(
        "Model estimate based on historical trading patterns. "
        "This is not a guarantee of future trading activity."
    )
else:
    st.warning("Prediction is unavailable for this bond.")

st.divider()

# Recent Trading Activity Trend
st.divider()

st.subheader("📊 Recent Trading Activity Trend")

active_30 = bond.get("active_days_30", 0)
active_60 = bond.get("active_days_60", 0)
active_90 = bond.get("active_days_90", 0)

# Estimate activity in the preceding 30-day periods
previous_30 = max(active_60 - active_30, 0)
previous_90 = max(active_90 - active_60, 0)

col1, col2, col3 = st.columns(3)

col1.metric(
    "Latest 30 Days",
    f"{active_30:.0f}"
)

col2.metric(
    "Previous 30 Days",
    f"{previous_30:.0f}",
    delta=f"{active_30 - previous_30:+.0f} days"
)

col3.metric(
    "Days 61–90",
    f"{previous_90:.0f}"
)

# Explain recent activity
if active_30 > previous_30:
    st.success(
        "Recent trading activity is higher than in the "
        "preceding 30-day period."
    )

elif active_30 < previous_30:
    st.warning(
        "Recent trading activity is lower than in the "
        "preceding 30-day period."
    )

else:
    st.info(
        "Recent trading activity is unchanged compared "
        "with the preceding 30-day period."
    )

# Historical trading metrics
st.subheader("Historical Trading Analysis")

historical_metrics = {
    "Active Trading Days": "active_trade_days",
    "Total Trade Records": "total_trades",
    "Days Since Last Trade": "days_since_last_trade",
    "Average Observed Price": "avg_price_liquidity",
    "Average Observed Yield": "avg_yield_liquidity",
    "Price Volatility": "price_volatility"
}

available_metrics = {
    label: column
    for label, column in historical_metrics.items()
    if column in df.columns
}

if available_metrics:
    metric_items = list(available_metrics.items())

    for start in range(0, len(metric_items), 3):
        cols = st.columns(3)

        for col, (label, column) in zip(
            cols,
            metric_items[start:start + 3]
        ):
            value = bond[column]

            if pd.isna(value):
                display_value = "Unavailable"
            elif isinstance(value, (int, float)):
                display_value = f"{value:,.2f}"
            else:
                display_value = str(value)

            col.metric(label, display_value)

st.divider()

# Risk observations
st.subheader("Risk Analysis")

risk_columns = [
    "price_position",
    "yield_band",
    "maturity_bucket",
    "price_volatility_band",
    "risk_observation"
]

available_risk_columns = [
    column for column in risk_columns
    if column in df.columns
]

if available_risk_columns:
    for column in available_risk_columns:
        value = bond[column]

        if pd.notna(value):
            st.write(
                f"**{column.replace('_', ' ').title()}:** {value}"
            )
else:
    st.info("No risk observations are available.")



# Explainable Bond Intelligence
st.divider()

st.subheader("🧠 Bond Intelligence Insights")

active_30 = bond.get("active_days_30", 0)
active_60 = bond.get("active_days_60", 0)
active_90 = bond.get("active_days_90", 0)
days_since_trade = bond.get("days_since_last_trade")

predicted_days = bond.get(
    "predicted_active_days_next_30"
)

# Recent activity explanation
st.markdown("### 1. Recent Trading Behaviour")

if active_90 == 0:
    st.warning(
        "No trading activity was recorded for this bond "
        "during the latest 90 calendar days."
    )

elif active_30 == 0:
    st.warning(
        "The bond has no recorded trading activity in the "
        "latest 30 days, despite having activity within "
        "the broader 90-day period."
    )

else:
    st.success(
        f"The bond recorded trading activity on "
        f"{int(active_30)} distinct days in the latest 30 days."
    )

# Last trade explanation
st.markdown("### 2. Trading Recency")

if pd.notna(days_since_trade):
    if days_since_trade > 90:
        st.warning(
            f"The last recorded trade was "
            f"{int(days_since_trade)} days ago. "
            "This indicates stale historical trading activity."
        )
    else:
        st.info(
            f"The last recorded trade was "
            f"{int(days_since_trade)} days ago."
        )

# Model forecast explanation
st.markdown("### 3. ML Forecast Interpretation")

if pd.notna(predicted_days):

    if predicted_days < 4:
        st.write(
            f"The Random Forest model estimates "
            f"{predicted_days:.2f} active trading days "
            "over the next 30 calendar days."
        )

        st.write(
            "The recent trading history provides limited "
            "evidence of near-term trading activity."
        )

    elif predicted_days < 10:
        st.write(
            f"The model estimates {predicted_days:.2f} "
            "active trading days over the next 30 days, "
            "indicating moderate expected activity."
        )

    else:
        st.write(
            f"The model estimates {predicted_days:.2f} "
            "active trading days over the next 30 days, "
            "indicating relatively high expected activity."
        )

# Final interpretation
st.markdown("### 4. Overall Intelligence")

st.info(
    "BondSense AI combines historical trading behaviour, "
    "rule-based liquidity classification, risk observations "
    "and machine-learning forecasts to provide analytical "
    "decision support."
)

st.caption(
    "These explanations describe observed data and model "
    "estimates. They do not establish causation or guarantee "
    "future market liquidity."
)

# SHAP Explainable AI
st.divider()
st.subheader("🔍 Why Did the Model Make This Prediction?")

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

# Load trained model
model = joblib.load("models/random_forest_liquidity.joblib")

# Load historical training data for SHAP background
training_df = pd.read_csv(
    "data/processed/bond_liquidity_training.csv"
)

background = training_df[feature_columns].sample(
    n=min(100, len(training_df)),
    random_state=42
)

# Prepare the selected bond's features
bond_input = pd.DataFrame(
    [bond[feature_columns].to_dict()]
)

# Access preprocessing and Random Forest
imputer = model.named_steps["imputer"]
regressor = model.named_steps["regressor"]

# Apply the same imputation used during training
background_processed = pd.DataFrame(
    imputer.transform(background),
    columns=feature_columns
)

bond_processed = pd.DataFrame(
    imputer.transform(bond_input),
    columns=feature_columns
)

# Calculate SHAP values
explainer = shap.TreeExplainer(
    regressor,
    data=background_processed
)

shap_values = explainer(bond_processed)

# Display selected bond prediction
prediction = regressor.predict(
    bond_processed.to_numpy()
)[0]

st.metric(
    "Model Prediction",
    f"{prediction:.2f} active days"
)

# Display SHAP waterfall chart
st.markdown("### Feature Contribution Breakdown")

fig = plt.figure(figsize=(11, 6))

shap.plots.waterfall(
    shap_values[0],
    max_display=10,
    show=False
)

st.pyplot(fig, clear_figure=True)
plt.close(fig)

st.caption(
    "Positive SHAP values increase the prediction relative "
    "to the baseline. Negative SHAP values decrease it. "
    "These are model contributions, not causal effects."
)
