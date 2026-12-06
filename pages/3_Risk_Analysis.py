
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.set_page_config(
    page_title="Risk Analysis | BondSense AI",
    page_icon="⚠️",
    layout="wide"
)

# -----------------------------------------
# LOAD DATA
# -----------------------------------------

BASE_DIR = Path(__file__).resolve().parents[1]

RISK_PATH = BASE_DIR / "data/processed/bond_risk_results.csv"
INTELLIGENCE_PATH = BASE_DIR / "data/processed/bond_intelligence.csv"


risk_df = pd.read_csv(RISK_PATH)
intelligence_df = pd.read_csv(INTELLIGENCE_PATH)

# Select only the columns needed from intelligence
liquidity_data = intelligence_df[
    ["ISIN", "liquidity_score", "liquidity_class"]
].copy()

# Remove possible duplicate liquidity columns from risk data
risk_df = risk_df.drop(
    columns=["liquidity_score", "liquidity_class"],
    errors="ignore"
)

df = pd.merge(
    risk_df,
    liquidity_data,
    on="ISIN",
    how="left",
    validate="one_to_one"
)


# -----------------------------------------
# PAGE STYLING
# -----------------------------------------

st.markdown("""
<style>
.block-container {
    padding-top: 2rem;
}
.section-title {
    font-size: 21px;
    font-weight: 650;
    color: #E6EDF3;
    margin-bottom: 12px;
}
</style>
""", unsafe_allow_html=True)

# -----------------------------------------
# HEADER
# -----------------------------------------

st.title("Bond Risk Intelligence")

st.caption(
    "Explore observed bond price, yield, maturity "
    "and price-volatility indicators."
)

st.divider()

# -----------------------------------------
# KPI METRICS
# -----------------------------------------

total_bonds = len(df)

premium_bonds = (df["price_position"] == "Premium").sum()
discount_bonds = (df["price_position"] == "Discount").sum()
high_volatility = (
    df["price_volatility_band"] == "Higher"
).sum()

c1, c2, c3, c4 = st.columns(4)

c1.metric("Total Bonds", f"{total_bonds:,}")
c2.metric("Premium Bonds", f"{premium_bonds:,}")
c3.metric("Discount Bonds", f"{discount_bonds:,}")
c4.metric("Higher Volatility", f"{high_volatility:,}")

st.divider()

# -----------------------------------------
# PRICE POSITION
# -----------------------------------------

left, right = st.columns(2)

with left:
    st.markdown(
        '<div class="section-title">Price Position</div>',
        unsafe_allow_html=True
    )

    price_counts = (
        df["price_position"]
        .value_counts()
        .reindex(
            ["Premium", "At Par", "Discount"],
            fill_value=0
        )
        .reset_index()
    )

    price_counts.columns = ["Price Position", "Bonds"]

    fig = px.pie(
        price_counts,
        names="Price Position",
        values="Bonds",
        hole=0.62,
        color="Price Position",
        color_discrete_map={
            "Premium": "#00D4AA",
            "At Par": "#3B82F6",
            "Discount": "#F59E0B"
        }
    )

    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#E6EDF3",
        margin=dict(t=20, b=20),
        height=330
    )

    st.plotly_chart(fig, use_container_width=True)

with right:
    st.markdown(
        '<div class="section-title">Yield Distribution</div>',
        unsafe_allow_html=True
    )

    yield_counts = (
        df["yield_band"]
        .value_counts()
        .reset_index()
    )

    yield_counts.columns = ["Yield Band", "Bonds"]

    fig2 = px.bar(
        yield_counts,
        x="Yield Band",
        y="Bonds",
        color="Bonds",
        color_continuous_scale=["#164E63", "#00D4AA"]
    )

    fig2.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#E6EDF3",
        coloraxis_showscale=False,
        xaxis_title="",
        yaxis_title="Number of Bonds",
        margin=dict(t=20, b=20),
        height=330
    )

    st.plotly_chart(fig2, use_container_width=True)

st.divider()

# -----------------------------------------
# MATURITY AND VOLATILITY
# -----------------------------------------

left, right = st.columns(2)

with left:
    st.markdown(
        '<div class="section-title">Maturity Exposure</div>',
        unsafe_allow_html=True
    )

    maturity_counts = (
        df["maturity_bucket"]
        .value_counts()
        .reset_index()
    )

    maturity_counts.columns = ["Maturity", "Bonds"]

    fig3 = px.bar(
        maturity_counts,
        x="Maturity",
        y="Bonds",
        color="Bonds",
        color_continuous_scale=["#164E63", "#00D4AA"]
    )

    fig3.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#E6EDF3",
        coloraxis_showscale=False,
        xaxis_title="",
        yaxis_title="Number of Bonds",
        margin=dict(t=20, b=20),
        height=330
    )

    st.plotly_chart(fig3, use_container_width=True)

with right:
    st.markdown(
        '<div class="section-title">Price Volatility</div>',
        unsafe_allow_html=True
    )

    volatility_counts = (
        df["price_volatility_band"]
        .value_counts()
        .reindex(
            ["Lower", "Medium", "Higher", "Unavailable"],
            fill_value=0
        )
        .reset_index()
    )

    volatility_counts.columns = ["Volatility", "Bonds"]

    fig4 = px.bar(
        volatility_counts,
        x="Volatility",
        y="Bonds",
        color="Volatility",
        color_discrete_map={
            "Lower": "#00D4AA",
            "Medium": "#3B82F6",
            "Higher": "#F59E0B",
            "Unavailable": "#64748B"
        }
    )

    fig4.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#E6EDF3",
        showlegend=False,
        xaxis_title="",
        yaxis_title="Number of Bonds",
        margin=dict(t=20, b=20),
        height=330
    )

    st.plotly_chart(fig4, use_container_width=True)

st.divider()

# -----------------------------------------
# INDIVIDUAL BOND RISK INSPECTION
# -----------------------------------------

st.markdown(
    '<div class="section-title">Individual Bond Risk Profile</div>',
    unsafe_allow_html=True
)

selected_isin = st.selectbox(
    "Select bond ISIN",
    df["ISIN"].dropna().unique().tolist()
)

bond = df[df["ISIN"] == selected_isin].iloc[0]

st.subheader(str(bond["issuer"]))
st.caption(f"ISIN: {selected_isin}")

a, b, c = st.columns(3)

a.metric(
    "Liquidity Score",
    f"{bond['liquidity_score']:.2f}/100"
    if pd.notna(bond["liquidity_score"])
    else "Unavailable"
)

b.metric(
    "Average Price",
    f"{bond['avg_price']:.2f}"
    if pd.notna(bond["avg_price"])
    else "Unavailable"
)

c.metric(
    "Average Yield",
    f"{bond['avg_yield']:.2f}%"
    if pd.notna(bond["avg_yield"])
    else "Unavailable"
)

a, b, c = st.columns(3)

a.metric("Price Position", str(bond["price_position"]))
b.metric("Yield Band", str(bond["yield_band"]))
c.metric("Price Volatility", str(bond["price_volatility_band"]))

st.write("**Maturity:**", bond["maturity_bucket"])
st.write("**Liquidity Classification:**", bond["liquidity_class"])

st.info(str(bond["risk_observation"]))

st.caption(
    "These are descriptive market-risk indicators based on "
    "observed historical data. They are not credit-default "
    "probabilities or investment recommendations."
)

# -----------------------------------------
# COMPLETE RISK TABLE
# -----------------------------------------

st.divider()

st.markdown(
    '<div class="section-title">Bond Risk Database</div>',
    unsafe_allow_html=True
)

st.dataframe(
    df[
        [
            "ISIN",
            "issuer",
            "avg_price",
            "avg_yield",
            "price_position",
            "yield_band",
            "maturity_bucket",
            "price_volatility_band",
            "liquidity_score"
        ]
    ],
    use_container_width=True,
    hide_index=True
)
