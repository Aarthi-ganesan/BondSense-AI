
from pathlib import Path
import pandas as pd

DATA_PATH = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "processed"
    / "bond_liquidity_results.csv"
)


def test_bond_isins_are_unique():
    df = pd.read_csv(DATA_PATH)

    assert not df.empty
    assert df["ISIN"].notna().all()
    assert df["ISIN"].is_unique


def test_liquidity_scores_are_valid():
    df = pd.read_csv(DATA_PATH)

    assert df["liquidity_score"].notna().all()
    assert df["liquidity_score"].between(0, 100).all()
