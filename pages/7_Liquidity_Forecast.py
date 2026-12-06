
import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Liquidity Forecast | BondSense AI",
    page_icon="📈",
    layout="wide"
)

st.title("📈 Bond Liquidity Forecast")
st.caption(
    "AI-powered prediction of expected bond trading activity "
    "over the next 30 calendar days."
)

# Load predictions
@st.cache_data
def load_predictions():
    return pd.read_csv(
        "data/processed/bond_liquidity_predictions.csv"
    )

df = load_predictions()

# KPI metrics
total_bonds = len(df)

high = (df["predicted_activity"] == "High Expected Activity").sum()
moderate = (
    df["predicted_activity"] == "Moderate Expected Activity"
).sum()
low = (df["predicted_activity"] == "Low Expected Activity").sum()

c1, c2, c3, c4 = st.columns(4)

c1.metric("Total Bonds", f"{total_bonds:,}")
c2.metric("High Expected Activity", f"{high:,}")
c3.metric("Moderate Expected Activity", f"{moderate:,}")
c4.metric("Low Expected Activity", f"{low:,}")

st.divider()

# Prediction distribution
left, right = st.columns(2)

with left:
    st.subheader("Expected Activity Distribution")

    activity_counts = df["predicted_activity"].value_counts()

    fig = px.pie(
        values=activity_counts.values,
        names=activity_counts.index,
        hole=0.5
    )

    st.plotly_chart(fig, use_container_width=True)

with right:
    st.subheader("Predicted Active Trading Days")

    fig = px.histogram(
        df,
        x="predicted_active_days_next_30",
        nbins=25,
        labels={
            "predicted_active_days_next_30":
            "Predicted active days in next 30 days"
        }
    )

    st.plotly_chart(fig, use_container_width=True)

st.divider()

# Top 10 bonds
st.subheader("Top 10 Bonds by Expected Trading Activity")

top_bonds = df.nlargest(
    10,
    "predicted_active_days_next_30"
)

st.dataframe(
    top_bonds[
        [
            "ISIN",
            "predicted_active_days_next_30",
            "predicted_activity"
        ]
    ],
    use_container_width=True,
    hide_index=True
)

st.divider()

# Search and filter
st.subheader("Explore Bond Forecasts")

search = st.text_input("Search by ISIN")

activity_filter = st.selectbox(
    "Filter by expected activity",
    [
        "All",
        "High Expected Activity",
        "Moderate Expected Activity",
        "Low Expected Activity"
    ]
)

filtered = df.copy()

if search:
    filtered = filtered[
        filtered["ISIN"].str.contains(
            search.strip(),
            case=False,
            na=False
        )
    ]

if activity_filter != "All":
    filtered = filtered[
        filtered["predicted_activity"] == activity_filter
    ]

st.write(f"Showing {len(filtered):,} bonds")

st.dataframe(
    filtered[
        [
            "ISIN",
            "active_days_30",
            "active_days_60",
            "active_days_90",
            "predicted_active_days_next_30",
            "predicted_activity"
        ]
    ],
    use_container_width=True,
    hide_index=True
)

# Download
csv = filtered.to_csv(index=False).encode("utf-8")

st.download_button(
    "Download Forecast Data",
    data=csv,
    file_name="bond_liquidity_forecast.csv",
    mime="text/csv"
)

st.caption(
    "Disclaimer: Forecasts are model-based estimates of historical "
    "trading activity patterns, not guarantees of future liquidity "
    "or investment recommendations."
)
