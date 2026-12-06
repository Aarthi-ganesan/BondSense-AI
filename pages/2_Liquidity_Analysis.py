
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.set_page_config(
    page_title="Liquidity Analysis | BondSense AI",
    page_icon="📈",
    layout="wide"
)

# Load consolidated data
BASE_DIR = Path(__file__).resolve().parents[1]
DATA_PATH = BASE_DIR / "data/processed/bond_intelligence.csv"

df = pd.read_csv(DATA_PATH)

# Theme
st.markdown("""
<style>
.block-container {
    padding-top: 2rem;
}
.section-title {
    font-size: 21px;
    font-weight: 650;
    color: #E6EDF3;
}
.info-card {
    background: #131F32;
    border: 1px solid #25344A;
    border-radius: 10px;
    padding: 18px;
}
</style>
""", unsafe_allow_html=True)

# Header
st.title("Liquidity Intelligence")
st.caption(
    "Understand bond liquidity through trading activity, "
    "traded value and trading recency."
)

st.divider()

# KPI metrics
c1, c2, c3 = st.columns(3)

c1.metric(
    "Average Liquidity Score",
    f"{df['liquidity_score'].mean():.2f}/100"
)

c2.metric(
    "Highly Liquid Bonds",
    int((df["liquidity_class"] == "Highly Liquid").sum())
)

c3.metric(
    "Low Liquidity Bonds",
    int((df["liquidity_class"] == "Low Liquidity").sum())
)

st.divider()

# Classification distribution
left, right = st.columns(2)

with left:
    st.markdown(
        '<div class="section-title">Liquidity Classification</div>',
        unsafe_allow_html=True
    )

    counts = (
        df["liquidity_class"]
        .value_counts()
        .reindex(
            ["Highly Liquid", "Moderately Liquid", "Low Liquidity"],
            fill_value=0
        )
        .reset_index()
    )

    counts.columns = ["Classification", "Bonds"]

    fig = px.bar(
        counts,
        x="Classification",
        y="Bonds",
        color="Classification",
        color_discrete_map={
            "Highly Liquid": "#00D4AA",
            "Moderately Liquid": "#3B82F6",
            "Low Liquidity": "#F59E0B"
        }
    )

    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#E6EDF3",
        showlegend=False,
        margin=dict(t=25, b=20),
        height=330
    )

    st.plotly_chart(fig, use_container_width=True)

with right:
    st.markdown(
        '<div class="section-title">Liquidity Score Distribution</div>',
        unsafe_allow_html=True
    )

    fig2 = px.histogram(
        df,
        x="liquidity_score",
        nbins=25,
        color_discrete_sequence=["#00D4AA"]
    )

    fig2.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#E6EDF3",
        xaxis_title="Liquidity Score",
        yaxis_title="Number of Bonds",
        margin=dict(t=25, b=20),
        height=330
    )

    st.plotly_chart(fig2, use_container_width=True)

st.divider()

# Score component analysis
st.markdown(
    '<div class="section-title">Liquidity Score Components</div>',
    unsafe_allow_html=True
)

component_data = pd.DataFrame({
    "Component": [
        "Trading Activity",
        "Traded Value",
        "Trading Recency"
    ],
    "Maximum Weight": [40, 35, 25]
})

fig3 = px.bar(
    component_data,
    x="Component",
    y="Maximum Weight",
    color="Component",
    color_discrete_sequence=[
        "#00D4AA", "#3B82F6", "#F59E0B"
    ]
)

fig3.update_layout(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font_color="#E6EDF3",
    showlegend=False,
    yaxis_title="Maximum Score Contribution",
    margin=dict(t=20, b=20),
    height=300
)

st.plotly_chart(fig3, use_container_width=True)

st.caption(
    "Scoring weights: Trading activity 40%, "
    "traded value 35%, trading recency 25%. "
    "These are heuristic weights, not an official market standard."
)

st.divider()

# Individual bond analysis
st.markdown(
    '<div class="section-title">Individual Bond Analysis</div>',
    unsafe_allow_html=True
)

selected_isin = st.selectbox(
    "Select a bond ISIN",
    df["ISIN"].tolist()
)

bond = df[df["ISIN"] == selected_isin].iloc[0]

st.subheader(str(bond["issuer"]))
st.caption(f"ISIN: {selected_isin}")

a, b, c = st.columns(3)

a.metric(
    "Liquidity Score",
    f"{bond['liquidity_score']:.2f}/100"
)

b.metric(
    "Classification",
    bond["liquidity_class"]
)

c.metric(
    "Active Trading Days",
    int(bond["active_trade_days"])
)

# Component breakdown
components = pd.DataFrame({
    "Component": [
        "Trading Activity",
        "Traded Value",
        "Trading Recency"
    ],
    "Score": [
        bond["activity_component"],
        bond["volume_component"],
        bond["recency_component"]
    ],
    "Maximum": [40, 35, 25]
})

fig4 = px.bar(
    components,
    x="Component",
    y="Score",
    color="Component",
    color_discrete_sequence=[
        "#00D4AA", "#3B82F6", "#F59E0B"
    ],
    text="Score"
)

fig4.update_layout(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font_color="#E6EDF3",
    showlegend=False,
    yaxis_title="Score Contribution",
    margin=dict(t=20, b=20),
    height=320
)

fig4.update_traces(texttemplate="%{text:.2f}")

st.plotly_chart(fig4, use_container_width=True)

st.info(str(bond["explanation"]))

st.caption(
    "Scores are relative percentile-based heuristic indicators "
    "calculated using the available historical dataset."
)
