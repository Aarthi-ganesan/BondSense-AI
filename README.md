# BondSense AI
### AI-Powered Corporate Bond Liquidity & Intelligence Platform

**[Live Demo](https://bondsense-ai-nesw.streamlit.app/) | [GitHub Repository](https://github.com/Aarthi-ganesan/BondSense-AI.git)**

**BondSense AI** is an AI-powered corporate bond analytics and decision-support platform designed to analyse historical trading behaviour, estimate future trading activity, and provide explainable bond-level intelligence.

The platform combines data engineering, feature engineering, rule-based liquidity scoring, machine learning, risk observations, and Explainable AI (XAI) through an interactive Streamlit dashboard.

---

## Project Overview

Corporate bond markets can have varying levels of trading activity, making it difficult to assess how frequently individual bonds are traded.

BondSense AI addresses this challenge by analysing historical corporate bond trading records and security information to generate:

- Historical liquidity assessments.
- Machine-learning-based future trading activity estimates.
- Bond-level risk observations.
- Comparative bond analytics.
- Explainable predictions using SHAP.

The objective is to transform historical bond data into interpretable analytical insights that support better-informed market research and decision-making.

## Key Features

### 1. Bond Explorer
- Search bonds using ISIN and issuer information.
- Explore individual bond characteristics.
- View historical trading and liquidity information.

### 2. Liquidity Analysis
- Rule-based liquidity scoring.
- Activity, trading-volume-proxy and recency components.
- Liquidity classification into:
  - Highly Liquid
  - Moderately Liquid
  - Low Liquidity
- Interactive visualizations and score distributions.

### 3. Risk Analysis
- Historical price position: Premium, Discount or At Par.
- Observed yield bands.
- Maturity buckets.
- Historical price volatility observations.

### 4. Bond Comparison
- Compare multiple corporate bonds.
- Analyse historical liquidity and risk metrics.
- Identify differences in trading behaviour.

### 5. Liquidity Forecasting
- Random Forest regression model.
- Estimates the number of distinct active trading days over the next 30 calendar days.
- Provides predicted activity classifications and visualizations.

### 6. Individual Bond Intelligence
- Consolidated bond-level intelligence profile.
- Historical trading behaviour.
- Recent trading activity analysis.
- ML-based liquidity forecast.
- Rule-based analytical insights.

### 7. Explainable AI with SHAP
- Explains individual Random Forest predictions.
- Uses SHAP waterfall visualizations.
- Shows positive and negative feature contributions.
- Helps interpret why the model produces a particular prediction.

### 8. Data Export
- Filter bond records.
- Export analytical results as CSV files.

---

## Machine Learning Approach

### Problem Definition

The machine-learning component is designed as a regression problem.

**Objective:** Predict the number of distinct days on which a corporate bond may record trading activity during the following 30 calendar days.

### Model

**Algorithm:** Random Forest Regressor

Random Forest was selected because it can capture nonlinear relationships between historical trading behaviour and future activity.

### Feature Engineering

The model uses ten historical features:

| Feature | Description |
|---|---|
| active_days_30 | Distinct active trading days in the previous 30 days |
| trade_records_30 | Trading records in the previous 30 days |
| active_days_60 | Distinct active trading days in the previous 60 days |
| trade_records_60 | Trading records in the previous 60 days |
| active_days_90 | Distinct active trading days in the previous 90 days |
| trade_records_90 | Trading records in the previous 90 days |
| avg_price_90 | Average observed price over the previous 90 days |
| avg_yield_90 | Average observed yield over the previous 90 days |
| total_quantity_90 | Historical quantity over the previous 90 days |
| total_nominal_value_90 | Historical nominal value over the previous 90 days |

Missing numerical feature values are handled using median imputation within the model pipeline.

### Target Variable

`active_days_next_30`

This represents the number of distinct trading days observed during the 30 calendar days following each observation date.

### Training and Validation

- Training dataset: 84,545 bond-date observations.
- Unique bonds represented: 2,935.
- Observation dates: 38 weekly dates.
- Validation strategy: Chronological train-test split.
- A 30-day separation is used to reduce overlap between training and test target windows.
- The same bonds can appear in both periods, so the evaluation measures temporal performance rather than generalization to entirely unseen bonds.

### Model Performance

| Evaluation Metric | Result |
|---|---:|
| Mean Absolute Error (MAE) | 0.9721 |
| Root Mean Squared Error (RMSE) | 1.8498 |
| R² Score | 0.5735 |
| Zero-prediction baseline MAE | 1.0887 |

The model achieved a lower MAE than the zero-prediction baseline on the held-out period.

These results are preliminary and should be interpreted in the context of the limited historical observation period and the relatively small number of temporal test dates.

---

## Explainable AI

BondSense AI integrates SHAP (SHapley Additive exPlanations) to interpret individual Random Forest predictions.

The SHAP waterfall chart illustrates how individual input features contribute to a prediction relative to the model's baseline output.

**Interpretation:**
- Positive SHAP contribution: pushes the prediction higher.
- Negative SHAP contribution: pushes the prediction lower.
- Baseline value: reference prediction for the selected background dataset.

This makes the model's behaviour more transparent and helps users understand the influence of historical trading features.

SHAP contributions describe model behaviour; they do not establish causal relationships.

---

## Liquidity Scoring Methodology

The platform initially calculates a rule-based liquidity score using three components:

| Component | Weight |
|---|---:|
| Historical trading activity | 40% |
| Trading volume proxy | 35% |
| Trading recency | 25% |

The final score is calculated using percentile-based component scores.

### Liquidity Classification

| Score | Classification |
|---|---|
| 70–100 | Highly Liquid |
| 40–below 70 | Moderately Liquid |
| Below 40 | Low Liquidity |

These are project-defined analytical thresholds, not official market classifications.

The rule-based liquidity score and machine-learning forecast are separate measures. The ML model predicts future active trading days rather than reproducing the rule-based liquidity score.

---

## Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Data Processing | Pandas, NumPy |
| Machine Learning | Scikit-learn |
| Explainable AI | SHAP |
| Visualization | Plotly, Matplotlib |
| Dashboard | Streamlit |
| Model Persistence | Joblib |
| Testing | Pytest |
| Development Environment | Visual Studio Code |

---

## Project Architecture

```text
BondSense-AI/
│
├── data/
│   └── processed/
│       ├── bond_features.csv
│       ├── bond_intelligence.csv
│       ├── bond_liquidity_predictions.csv
│       ├── bond_liquidity_results.csv
│       ├── bond_liquidity_training.csv
│       ├── bond_risk_results.csv
│       ├── bond_trades_cleaned.csv
│       ├── bond_trades_merged.csv
│       └── enhanced_bond_intelligence.csv
│
├── models/
│   └── random_forest_liquidity.joblib
│
├── src/
│   ├── data/
│   │   ├── inspect_data.py
│   │   ├── clean_data.py
│   │   ├── merge_datasets.py
│   │   └── check_merged_data.py
│   │
│   ├── features/
│   │   ├── feature_engineering.py
│   │   ├── liquidity_classification.py
│   │   └── validate_liquidity.py
│   │
│   ├── models/
│   │   ├── build_training_dataset.py
│   │   ├── train_liquidity_model.py
│   │   ├── predict_bond_liquidity.py
│   │   ├── build_enhanced_bond_intelligence.py
│   │   ├── test_shap_explanation.py
│   │   ├── validate_training_dataset.py
│   │   └── validate_predictions.py
│   │
│   └── valuation/
│       ├── bond_risk_analysis.py
│       └── build_bond_intelligence.py
│
├── pages/
│   ├── 1_Bond_Explorer.py
│   ├── 2_Liquidity_Analysis.py
│   ├── 3_Risk_Analysis.py
│   ├── 4_Bond_Comparison.py
│   ├── 5_Methodology.py
│   ├── 6_Data_Export.py
│   ├── 7_Liquidity_Forecast.py
│   └── 8_Bond_Intelligence_Profile.py
│
├── tests/
│   ├── test_liquidity.py
│   ├── test_predictions.py
│   └── test_data_integrity.py
│
├── app.py
├── requirements.txt
├── README.md
└── .gitignore
```

---

## Installation and Setup

### Prerequisites

- Python 3.11 or compatible version.
- Git.
- Required project datasets and trained model files.

### 1. Clone the Repository

```bash
git clone https://github.com/Aarthi-ganesan/BondSense-AI.git

cd BondSense-AI
```

### 2. Create a Virtual Environment

**Windows PowerShell:**

```powershell
python -m venv venv

venv\Scripts\activate
```

### 3. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Run the Application

```bash
python -m streamlit run app.py
```

The application will open in your browser at the local Streamlit address.

### 5. Run Automated Tests

```bash
python -m pip install pytest

python -m pytest tests/ -v
```

The tests cover liquidity score validation, classification logic, prediction validity and dataset integrity.

---

## Data and Processing

The project uses historical corporate bond trading records and a corporate bond security master.

The processing workflow includes:

1. Loading and inspecting historical trade records.
2. Cleaning column names, dates and numerical fields.
3. Matching historical trades with security master information using ISIN.
4. Aggregating bond-level trading features.
5. Calculating rule-based liquidity scores.
6. Generating historical risk observations.
7. Constructing chronological ML training samples.
8. Training and validating the Random Forest model.
9. Generating bond-level predictions.
10. Producing explainable bond intelligence.

The repository contains processed datasets and the trained model required by the dashboard. Raw source datasets are excluded from the repository.

---

## Limitations and Future Improvements

### Current Limitations

- The available reference security master has missing credit rating information.
- Live bid-ask spreads and order-book depth are unavailable.
- The platform uses historical observations rather than live executable market quotes.
- Historical observed yields and prices are not independent fair-value estimates.
- The ML model is trained on a limited historical period and requires further out-of-time validation.
- Predicted active trading days do not guarantee that a bond can be bought or sold at a particular time or price.

### Potential Future Enhancements

- Integration of real-time market data and order-book information.
- Improved credit risk analysis using reliable rating and issuer information.
- Bond valuation using complete coupon and cash-flow data.
- Extended model validation across longer historical periods.
- Advanced liquidity deterioration monitoring.
- More sophisticated natural-language bond analytics.

---

## Disclaimer

BondSense AI is an educational and analytical decision-support project.

Its outputs are based on available historical data, rule-based calculations and machine-learning estimates. They are not personalized investment recommendations, guarantees of future liquidity, or guarantees of investment returns.

The platform does not execute trades or provide real-time trading instructions.


