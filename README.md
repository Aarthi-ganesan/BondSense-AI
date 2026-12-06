# BondSense AI – Corporate Bond Liquidity & Valuation Intelligence

BondSense AI is a data-driven platform designed to analyze Indian corporate bonds and provide insights into bond liquidity, market activity, observed prices, yields, and maturity-related risk indicators.

The application processes historical bond trading data and security master information to generate explainable liquidity scores and interactive bond analytics.

## Key Features

- **Bond Explorer:** Search and filter bonds using ISIN, issuer, liquidity category, and maturity.
- **Liquidity Analysis:** Analyze liquidity scores, activity, trading volume, and recency.
- **Risk Analysis:** Explore observed price positions, yield bands, maturity buckets, and price volatility.
- **Bond Comparison:** Compare multiple bonds using their market indicators.
- **Methodology:** Understand the scoring approach, data pipeline, and limitations.
- **Data Export:** Download filtered bond intelligence data as CSV.

## Technology Stack

- **Programming:** Python
- **Data Processing:** Pandas, NumPy
- **Dashboard:** Streamlit
- **Visualization:** Plotly
- **Data Format:** CSV, Excel

## Project Architecture

```text
Raw Bond Data
     |
     v
Data Inspection
     |
     v
Data Merging and Cleaning
     |
     v
Feature Engineering
     |
     v
Liquidity Scoring and Classification
     |
     v
Bond Risk Indicators
     |
     v
Bond Intelligence Dataset
     |
     v
Interactive Streamlit Dashboard
```

## Liquidity Scoring Methodology

Bond liquidity is estimated using three components:

| Component | Weight |
|---|---:|
| Trading activity | 40% |
| Trading volume | 35% |
| Trading recency | 25% |

The weighted components produce a liquidity score from 0 to 100.

### Liquidity Categories

- **Highly Liquid:** Score ≥ 70
- **Moderately Liquid:** Score ≥ 40 and below 70
- **Low Liquidity:** Score below 40

These are initial project-defined categories, not official market classifications.

## Dataset

The project uses historical corporate bond trading records and a security master dataset.

The processed dataset contains:
- 18,524 matched trade records
- 1,349 unique bonds
- Historical price and yield observations
- Issuer and maturity information where available

## Installation and Execution

### 1. Clone the repository

```bash
git clone <your-github-repository-url>
cd BondSense-AI
```

### 2. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 3. Run the dashboard

```bash
python -m streamlit run app.py
```

## Important Limitations

- Liquidity scores are based on a transparent, rule-based heuristic rather than a trained machine learning model.
- Scores are relative to the bonds and historical period in the dataset.
- Credit ratings were unavailable in the collected security master data.
- Some bonds have incomplete maturity and coupon information.
- Observed historical prices and yields should not be interpreted as independently calculated fair values or credit-risk predictions.

## Future Improvements

- Incorporate additional reliable market data sources.
- Improve traded-value calculations after validating source units.
- Develop and validate predictive models using independent future trading outcomes.
- Enhance bond valuation analytics with appropriate cash-flow and market inputs.

## Project Status

**MVP implemented:** Data processing, feature engineering, liquidity classification, risk indicators, and interactive dashboard.