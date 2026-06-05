import os
import sys

sys.path.append(os.path.abspath("src"))

from schema_validator import SchemaValidator


def test_valid_setup_schema():
    sample_setup = {
        "setup_name": "Breakout Retest Acceptance",
        "setup_type": "Directional",
        "direction": "Long",
        "pod": "POD-1 Structural Expansion",
        "entry_logic": {
            "entry_type": "retest",
            "retest_zone_factor": 0.10,
            "close_position_min": 0.60,
            "score_min": 6.50,
            "liquidity_min": 0.60,
            "volume_ratio_min": 1.20,
            "spread_max_percent": 0.50
        },
        "lookback": {
            "breakout_window": 20,
            "volume_window": 20
        },
        "stop_loss": {
            "atr_multiplier": 1.2
        },
        "targets": [
            {"multiple": 1.5},
            {"multiple": 2.5}
        ],
        "score_weights": {
            "Structure": 25,
            "Positioning": 25,
            "Regime": 15,
            "Microstructure": 15,
            "Interaction": 20
        },
        "ttl": {
            "entry_expiry_bars": 5,
            "trade_expiry_bars": 20
        },
        "re_entry": {
            "allowed": True,
            "max_count": 1
        }
    }

    result = SchemaValidator.validate_setup(sample_setup)

    assert result["valid"] is True
