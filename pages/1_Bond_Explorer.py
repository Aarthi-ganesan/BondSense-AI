
import streamlit as st
import pandas as pd
from pathlib import Path

# Page configuration
st.set_page_config(
    page_title="Bond Explorer | BondSense AI",
    page_icon="🔎",
    layout="wide"
)

# Load data
BASE_DIR = Path(__file__).resolve().parents[1]

DATA_PATH = (
    BASE_DIR / "data/processed/bond_intelligence.csv"
)

df = pd.read_csv(DATA_PATH)

# Sidebar branding
st.sidebar.title("BondSense AI")
st.sidebar.caption("Fixed Income Intelligence")
st.sidebar.divider()

# Page heading
st.title("Bond Explorer")
st.caption(
    "Search, filter and inspect Indian corporate bonds."
)

st.divider()

# Search
st.subheader("Find a Bond")

search = st.text_input(
    "Search by ISIN or issuer",
    placeholder="Example: RELIANCE or INE002A07809"
)

# Filters
col1, col2 = st.columns(2)

with col1:
    liquidity_options = [
        "All",
        "Highly Liquid",
        "Moderately Liquid",
        "Low Liquidity"
    ]

    selected_liquidity = st.selectbox(
        "Liquidity Classification",
        liquidity_options
    )

with col2:
    maturity_options = ["All"] + sorted(
        df["maturity_bucket"].dropna().unique().tolist()
    )

    selected_maturity = st.selectbox(
        "Maturity",
        maturity_options
    )

# Apply filters
filtered = df.copy()

if search:
    filtered = filtered[
        filtered["ISIN"].str.contains(
            search, case=False, na=False
        )
        |
        filtered["issuer"].str.contains(
            search, case=False, na=False
        )
    ]

if selected_liquidity != "All":
    filtered = filtered[
        filtered["liquidity_class"] == selected_liquidity
    ]

if selected_maturity != "All":
    filtered = filtered[
        filtered["maturity_bucket"] == selected_maturity
    ]

# Results
st.divider()

st.subheader("Bond Results")

st.write(f"Found **{len(filtered):,} bonds**")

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

st.dataframe(
    filtered[display_columns],
    use_container_width=True,
    hide_index=True
)

# Individual bond selection
st.divider()
st.subheader("Individual Bond Details")

if not filtered.empty:

    selected_isin = st.selectbox(
        "Select an ISIN",
        filtered["ISIN"].tolist()
    )

    bond = filtered[
        filtered["ISIN"] == selected_isin
    ].iloc[0]

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Liquidity Score",
        f"{bond['liquidity_score']:.2f}/100"
    )

    c2.metric(
        "Average Price",
        f"{bond['avg_price_liquidity']:.2f}"
    )

    c3.metric(
        "Average Yield",
        f"{bond['avg_yield_liquidity']:.2f}%"
        if pd.notna(bond["avg_yield_liquidity"])
        else "Unavailable"
    )

    st.write("**Issuer:**", bond["issuer"])
    st.write("**Liquidity:**", bond["liquidity_class"])
    st.write("**Maturity:**", bond["maturity_bucket"])
    st.write(
        "**Price Volatility:**",
        bond["price_volatility_band"]
    )
    st.write("**Bond Profile:**", bond["bond_profile"])

else:
    st.warning("No bonds match your search and filters.")
