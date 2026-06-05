import os
import sys

sys.path.append(os.path.abspath("src"))

from setup_scorer import SetupScorer


def test_setup_scorer_allows_strong_or_premium():
    weights = {
        "Structure": 25,
        "Positioning": 25,
        "Regime": 15,
        "Microstructure": 15,
        "Interaction": 20
    }

    row = {
        "liquidity_score": 0.8,
        "regime": "NORMAL",
        "spread_pct": 0.3,
        "ipse_alignment": 3,
        "microstructure_state": "HIGH_QUALITY"
    }

    scorer = SetupScorer(weights)
    result = scorer.calculate(row)

    assert result["total_score"] >= 6.5
    assert result["tier"] in ["STRONG", "PREMIUM"]
