
from pathlib import Path
import pandas as pd

DATA_PATH = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "processed"
    / "bond_liquidity_predictions.csv"
)


def test_predictions_are_available():
    df = pd.read_csv(DATA_PATH)

    assert not df.empty
    assert df["predicted_active_days_next_30"].notna().all()


def test_predictions_within_valid_range():
    df = pd.read_csv(DATA_PATH)

    predictions = df["predicted_active_days_next_30"]

    assert predictions.between(0, 30).all()
    assert df["ISIN"].is_unique
