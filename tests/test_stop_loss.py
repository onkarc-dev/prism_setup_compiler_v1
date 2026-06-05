import os
import sys

sys.path.append(os.path.abspath("src"))

from risk_levels import RiskLevels


def test_stop_loss_and_targets():
    result = RiskLevels.calculate(
        entry_price=105,
        atr=2,
        retest_zone_low=100,
        atr_multiplier=1.2
    )

    assert result["stop_loss"] == 100
    assert result["R"] == 5
    assert result["target1"] == 112.5
    assert result["target2"] == 117.5
