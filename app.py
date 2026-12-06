
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# ------------------------------------------------
# PAGE CONFIGURATION
# ------------------------------------------------

st.set_page_config(
    page_title="BondSense AI | Intelligence",
    page_icon="📊",
    layout="wide"
)
# SIDEBAR BRANDING

with st.sidebar:
    st.markdown("""
        <div style="padding: 12px 0 24px 0;">
            <h2 style="color:#00D4AA; margin-bottom:0;">
                ◈ BondSense AI
            </h2>
            <p style="color:#94A3B8; font-size:12px;">
                CORPORATE BOND INTELLIGENCE
            </p>
        </div>
    """, unsafe_allow_html=True)

    st.divider()

    st.caption("MARKET ANALYTICS")

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data/processed/bond_intelligence.csv"

df = pd.read_csv(DATA_PATH)

# ------------------------------------------------
# CUSTOM CSS
# ------------------------------------------------

st.markdown("""
<style>
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }

    .main-header {
        font-size: 34px;
        font-weight: 750;
        color: #E6EDF3;
        margin-bottom: 2px;
    }

    .sub-header {
        color: #8B9BB0;
        font-size: 14px;
        margin-bottom: 28px;
    }

    .metric-card {
        background: #131F32;
        border: 1px solid #25344A;
        padding: 20px;
        border-radius: 12px;
    }

    .metric-label {
        color: #8B9BB0;
        font-size: 13px;
    }

    .metric-value {
        color: #E6EDF3;
        font-size: 29px;
        font-weight: 700;
        margin-top: 8px;
    }

    .section-header {
        color: #E6EDF3;
        font-size: 20px;
        font-weight: 650;
        margin-top: 12px;
        margin-bottom: 14px;
    }

    div[data-testid="stDataFrame"] {
        border: 1px solid #25344A;
        border-radius: 10px;
    }
</style>
""", unsafe_allow_html=True)

# ------------------------------------------------
# HEADER
# ------------------------------------------------

st.markdown(
    '<div class="main-header">BondSense AI</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="sub-header">'
    'CORPORATE BOND LIQUIDITY & VALUATION INTELLIGENCE'
    '</div>',
    unsafe_allow_html=True
)

# ------------------------------------------------
# KPI METRICS
# ------------------------------------------------

total_bonds = len(df)

highly_liquid = (
    df["liquidity_class"] == "Highly Liquid"
).sum()

average_score = df["liquidity_score"].mean()

average_yield = df["avg_yield_liquidity"].mean()

c1, c2, c3, c4 = st.columns(4)

metrics = [
    (c1, "TOTAL BONDS", f"{total_bonds:,}"),
    (c2, "HIGHLY LIQUID", f"{highly_liquid:,}"),
    (c3, "AVG. LIQUIDITY SCORE", f"{average_score:.2f}"),
    (c4, "AVG. OBSERVED YIELD", f"{average_yield:.2f}%")
]

for col, label, value in metrics:
    with col:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
        </div>
        """, unsafe_allow_html=True)

st.divider()

# ------------------------------------------------
# LIQUIDITY DISTRIBUTION
# ------------------------------------------------

left, right = st.columns([1.1, 1])

with left:
    st.markdown(
        '<div class="section-header">Liquidity Distribution</div>',
        unsafe_allow_html=True
    )

    liquidity_counts = (
        df["liquidity_class"]
        .value_counts()
        .reindex(
            ["Highly Liquid", "Moderately Liquid", "Low Liquidity"],
            fill_value=0
        )
        .reset_index()
    )

    liquidity_counts.columns = ["Category", "Bonds"]

    color_map = {
        "Highly Liquid": "#00D4AA",
        "Moderately Liquid": "#3B82F6",
        "Low Liquidity": "#F59E0B"
    }

    fig = px.pie(
        liquidity_counts,
        names="Category",
        values="Bonds",
        hole=0.65,
        color="Category",
        color_discrete_map=color_map
    )

    fig.update_traces(
        textposition="inside",
        textinfo="percent",
        marker=dict(line=dict(color="#0B1220", width=3))
    )

    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#E6EDF3",
        legend_title_text="",
        margin=dict(t=20, b=20, l=10, r=10),
        height=340
    )

    st.plotly_chart(fig, use_container_width=True)

with right:
    st.markdown(
        '<div class="section-header">Maturity Distribution</div>',
        unsafe_allow_html=True
    )

    maturity_counts = (
        df["maturity_bucket"]
        .value_counts()
        .reset_index()
    )

    maturity_counts.columns = ["Maturity", "Bonds"]

    fig2 = px.bar(
        maturity_counts,
        x="Maturity",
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
        margin=dict(t=20, b=20, l=10, r=10),
        height=340
    )

    st.plotly_chart(fig2, use_container_width=True)

# ------------------------------------------------
# TOP BONDS
# ------------------------------------------------

st.divider()

st.markdown(
    '<div class="section-header">Top 10 Bonds by Liquidity</div>',
    unsafe_allow_html=True
)

top_bonds = df.nlargest(10, "liquidity_score")

st.dataframe(
    top_bonds[
        [
            "ISIN",
            "issuer",
            "liquidity_score",
            "liquidity_class",
            "avg_price_liquidity",
            "avg_yield_liquidity"
        ]
    ],
    use_container_width=True,
    hide_index=True
)

st.caption(
    "BondSense AI | Scores are relative, data-driven "
    "heuristic indicators based on the available dataset."
)
