import os
import sys

sys.path.append(os.path.abspath("src"))

from entry_engine import EntryEngine


def test_breakout_and_retest_detection():
    config = {
        "entry_logic": {
            "entry_type": "retest",
            "retest_zone_factor": 0.10,
            "close_position_min": 0.60,
            "score_min": 6.50,
            "vwap_above": True,
            "liquidity_min": 0.60,
            "volume_ratio_min": 1.20,
            "spread_max_percent": 0.50
        }
    }

    engine = EntryEngine(config)

    breakout = engine.detect_breakout(
        close_price=105,
        previous_high=100
    )

    engine.set_breakout(
        breakout_level=100,
        atr=2
    )

    retest = engine.check_retest(
        low_price=99.8,
        high_price=100.5
    )

    assert breakout is True
    assert retest is True
