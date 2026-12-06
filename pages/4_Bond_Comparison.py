
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.set_page_config(
    page_title="Bond Comparison | BondSense AI",
    page_icon="⚖️",
    layout="wide"
)

# Load datasets
BASE_DIR = Path(__file__).resolve().parents[1]

intelligence_path = BASE_DIR / "data/processed/bond_intelligence.csv"
risk_path = BASE_DIR / "data/processed/bond_risk_results.csv"

intelligence = pd.read_csv(intelligence_path)
risk = pd.read_csv(risk_path)
intelligence = intelligence[
    [
        "ISIN",
        "issuer",
        "liquidity_score",
        "liquidity_class"
    ]
]

risk = risk[
    [
        "ISIN",
        "issuer",
        "avg_price",
        "avg_yield",
        "price_position",
        "yield_band",
        "maturity_bucket",
        "price_volatility_band"
    ]
].rename(columns={
    "issuer": "risk_issuer",
    "avg_price": "avg_price_risk",
    "avg_yield": "avg_yield_risk"
})
df = pd.merge(
    intelligence,
    risk,
    on="ISIN",
    how="inner",
    suffixes=("_intelligence", "_risk"),
    validate="one_to_one"
)

# Header
st.title("Bond Comparison")
st.caption(
    "Compare corporate bonds across liquidity, "
    "pricing, yield and risk indicators."
)

st.divider()

# Bond selection
st.subheader("Select Bonds to Compare")

bond_options = {
    f"{row['issuer']} | {row['ISIN']}": row["ISIN"]
    for _, row in df.iterrows()
}

selected_labels = st.multiselect(
    "Choose 2 to 4 bonds",
    options=list(bond_options.keys()),
    max_selections=4,
    placeholder="Search and select bonds..."
)

if len(selected_labels) < 2:
    st.info("Select at least two bonds to begin comparison.")

else:
    selected_isins = [
        bond_options[label] for label in selected_labels
    ]

    comparison = df[
        df["ISIN"].isin(selected_isins)
    ].copy()

    comparison = comparison.set_index("ISIN").loc[
        selected_isins
    ].reset_index()

    st.divider()

    # Comparison cards
    st.subheader("Liquidity Comparison")

    cols = st.columns(len(comparison))

    for col, (_, bond) in zip(cols, comparison.iterrows()):
        with col:
            st.markdown(f"**{bond['issuer']}**")
            st.caption(bond["ISIN"])

            st.metric(
                "Liquidity Score",
                f"{bond['liquidity_score']:.2f}/100"
            )

            st.write(bond["liquidity_class"])

    # Metric comparison chart
    st.divider()
    st.subheader("Liquidity Score Comparison")

    fig = px.bar(
        comparison,
        x="ISIN",
        y="liquidity_score",
        color="liquidity_class",
        color_discrete_map={
            "Highly Liquid": "#00D4AA",
            "Moderately Liquid": "#3B82F6",
            "Low Liquidity": "#F59E0B"
        },
        hover_data=["issuer"]
    )

    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#E6EDF3",
        yaxis_title="Liquidity Score",
        xaxis_title="ISIN",
        margin=dict(t=20, b=20),
        height=350
    )

    st.plotly_chart(fig, use_container_width=True)

    # Detailed comparison
    st.divider()
    st.subheader("Detailed Comparison")

    metrics = {
        "Issuer": "issuer",
        "Liquidity Score": "liquidity_score",
        "Liquidity Class": "liquidity_class",
        "Average Price": "avg_price_risk",
        "Average Yield (%)": "avg_yield_risk",
        "Price Position": "price_position",
        "Yield Band": "yield_band",
        "Maturity": "maturity_bucket",
        "Price Volatility": "price_volatility_band"
    }

    comparison_table = pd.DataFrame({
        "Metric": list(metrics.keys())
    })

    for _, bond in comparison.iterrows():
        comparison_table[bond["ISIN"]] = [
            bond[column] for column in metrics.values()
        ]

    st.dataframe(
        comparison_table,
        use_container_width=True,
        hide_index=True
    )

    # Export
    csv_data = comparison_table.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="Download Comparison as CSV",
        data=csv_data,
        file_name="bondsense_bond_comparison.csv",
        mime="text/csv"
    )

    st.caption(
        "Comparison uses historical observations and heuristic "
        "liquidity indicators. It is not an investment recommendation."
    )
