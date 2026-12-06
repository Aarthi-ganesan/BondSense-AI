
import streamlit as st
import pandas as pd
from pathlib import Path

st.set_page_config(
    page_title="Methodology | BondSense AI",
    page_icon="📊",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parents[1]

FEATURE_PATH = BASE_DIR / "data/processed/bond_features.csv"
INTELLIGENCE_PATH = BASE_DIR / "data/processed/bond_intelligence.csv"
CLEAN_PATH = BASE_DIR / "data/processed/bond_trades_cleaned.csv"

features = pd.read_csv(FEATURE_PATH)
intelligence = pd.read_csv(INTELLIGENCE_PATH)
trades = pd.read_csv(CLEAN_PATH)

st.title("Methodology & Data Quality")
st.caption(
    "Understanding the data, scoring methodology and limitations "
    "behind BondSense AI."
)

st.divider()

# DATASET OVERVIEW

st.subheader("1. Dataset Overview")

c1, c2, c3 = st.columns(3)

c1.metric("Unique Bonds", f"{intelligence['ISIN'].nunique():,}")
c2.metric("Historical Trade Records", f"{len(trades):,}")
c3.metric("Unique Issuers", f"{intelligence['issuer'].nunique():,}")

st.write(
    "The project combines historical corporate bond trading "
    "records with available security master information."
)

st.divider()

# LIQUIDITY METHODOLOGY

st.subheader("2. Liquidity Scoring Methodology")

st.write(
    "BondSense AI calculates a relative liquidity score "
    "using three observable trading indicators."
)

score_data = pd.DataFrame({
    "Component": [
        "Trading Activity",
        "Traded Value",
        "Trading Recency"
    ],
    "Weight": ["40%", "35%", "25%"],
    "Description": [
        "Number of active trading days",
        "Aggregated nominal trade value",
        "How recently the bond was traded"
    ]
})

st.dataframe(score_data, hide_index=True, use_container_width=True)

st.markdown("""
**Liquidity Score Formula**

\[
L = 100 \times (0.40A + 0.35V + 0.25R)
\]

Where:

- A = percentile rank of active trading days
- V = percentile rank of aggregated nominal trade value
- R = recency score based on days since last trade
""")

st.info(
    "The liquidity score is a relative, data-driven heuristic. "
    "It is not an official exchange liquidity rating or a trained "
    "machine-learning prediction."
)

st.divider()

# CLASSIFICATION

st.subheader("3. Liquidity Classification")

st.dataframe(
    pd.DataFrame({
        "Score Range": ["70–100", "40–below 70", "Below 40"],
        "Classification": [
            "Highly Liquid",
            "Moderately Liquid",
            "Low Liquidity"
        ]
    }),
    hide_index=True,
    use_container_width=True
)

st.caption(
    "These are initial project-defined thresholds, not "
    "official market classifications."
)

st.divider()

# RISK METHODOLOGY

st.subheader("4. Risk Indicators")

st.markdown("""
- **Price Position:** Compares observed average price with par value.
- **Yield Band:** Groups bonds according to observed yield.
- **Maturity Bucket:** Groups bonds by remaining time to maturity.
- **Price Volatility:** Describes historical variation in observed prices.

These indicators describe historical market behaviour. They do not
represent credit-default probabilities or guaranteed future outcomes.
""")

st.divider()

# DATA QUALITY

st.subheader("5. Data Quality & Limitations")

missing_rating = (
    trades["Credit Rating"].isna().sum()
    if "Credit Rating" in trades.columns else None
)

col1, col2 = st.columns(2)

with col1:
    st.markdown("**Available data**")
    st.write("- Historical trade dates")
    st.write("- Bond ISIN and issuer information")
    st.write("- Observed price and yield")
    st.write("- Available maturity information")

with col2:
    st.markdown("**Current limitations**")
    st.write("- Credit ratings are unavailable in the collected security master.")
    st.write("- Some coupon and maturity fields are missing.")
    st.write("- Historical trading data does not guarantee future liquidity.")
    st.write("- No independently validated ML prediction is currently used.")

if missing_rating is not None:
    st.metric(
        "Missing Credit Rating Records",
        f"{missing_rating:,} / {len(trades):,}"
    )

st.divider()

st.subheader("6. Data Processing Pipeline")

st.code("""
Raw Exchange Data
       |
       v
Data Inspection
       |
       v
ISIN-Based Dataset Matching
       |
       v
Data Cleaning
       |
       v
Feature Engineering
       |
       v
Liquidity Scoring
       |
       v
Bond Risk Analysis
       |
       v
Bond Intelligence Dashboard
""", language="text")

st.caption(
    "BondSense AI | Transparent corporate bond liquidity "
    "and historical market-risk intelligence."
)
