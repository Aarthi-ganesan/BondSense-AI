
import streamlit as st
import pandas as pd
from pathlib import Path

st.set_page_config(
    page_title="Data Export | BondSense AI",
    page_icon="📥",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_PATH = BASE_DIR / "data/processed/bond_intelligence.csv"

df = pd.read_csv(DATA_PATH)

st.title("Bond Screener & Data Export")
st.caption(
    "Filter corporate bonds using liquidity and observed market indicators."
)

st.divider()

# FILTERS
st.subheader("Filter Bonds")

col1, col2 = st.columns(2)

with col1:
    liquidity_options = ["All"] + sorted(
        df["liquidity_class"].dropna().unique().tolist()
    )

    selected_liquidity = st.selectbox(
        "Liquidity Classification",
        liquidity_options
    )

with col2:
    issuer_options = ["All"] + sorted(
        df["issuer"].dropna().unique().tolist()
    )

    selected_issuer = st.selectbox(
        "Issuer",
        issuer_options
    )

min_yield = float(df["avg_yield_liquidity"].min())
max_yield = float(df["avg_yield_liquidity"].max())

yield_range = st.slider(
    "Observed Yield Range (%)",
    min_value=min_yield,
    max_value=max_yield,
    value=(min_yield, max_yield)
)

min_score, max_score = st.slider(
    "Liquidity Score Range",
    min_value=0,
    max_value=100,
    value=(0, 100)
)

# APPLY FILTERS
filtered = df.copy()

if selected_liquidity != "All":
    filtered = filtered[
        filtered["liquidity_class"] == selected_liquidity
    ]

if selected_issuer != "All":
    filtered = filtered[
        filtered["issuer"] == selected_issuer
    ]

filtered = filtered[
    filtered["avg_yield_liquidity"].between(
        yield_range[0], yield_range[1]
    )
]

filtered = filtered[
    filtered["liquidity_score"].between(
        min_score, max_score
    )
]

st.divider()

# RESULTS
st.subheader("Filtered Bond Results")

c1, c2 = st.columns(2)

c1.metric("Matching Bonds", f"{len(filtered):,}")
c2.metric(
    "Average Liquidity Score",
    f"{filtered['liquidity_score'].mean():.2f}"
    if not filtered.empty else "N/A"
)

display_columns = [
    "ISIN",
    "issuer",
    "liquidity_score",
    "liquidity_class",
    "avg_price_liquidity",
    "avg_yield_liquidity",
    "maturity_bucket",
    "price_volatility_band"
]

available_columns = [
    col for col in display_columns if col in filtered.columns
]

st.dataframe(
    filtered[available_columns],
    use_container_width=True,
    hide_index=True
)

# DOWNLOAD
csv_data = filtered[available_columns].to_csv(
    index=False
).encode("utf-8")

st.download_button(
    label="Download Filtered Bonds CSV",
    data=csv_data,
    file_name="bondsense_filtered_bonds.csv",
    mime="text/csv",
    disabled=filtered.empty
)

st.caption(
    "Results are based on available historical observations "
    "and project-defined liquidity indicators."
)
