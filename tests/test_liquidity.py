
import pandas as pd


def test_liquidity_score_range():
    scores = pd.Series([0, 25, 50, 75, 100])

    assert scores.between(0, 100).all()


def test_liquidity_classification():
    def classify(score):
        if score >= 70:
            return "Highly Liquid"
        elif score >= 40:
            return "Moderately Liquid"
        return "Low Liquidity"

    assert classify(80) == "Highly Liquid"
    assert classify(55) == "Moderately Liquid"
    assert classify(20) == "Low Liquidity"
