import os
import sys
import tempfile

sys.path.append(os.path.abspath("src"))

from audit_logger import AuditLogger


def test_logger_writes_files():
    with tempfile.TemporaryDirectory() as tmpdir:
        logger = AuditLogger(output_dir=tmpdir)
        logger.log_audit({"event": "TEST"})
        logger.log_trade({
            "trade_id": 1,
            "entry_time": "2024-01-01",
            "entry_type": "RETEST_ACCEPTANCE",
            "entry_price": 100,
            "stop_loss": 98,
            "target1": 103,
            "target2": 105,
            "exit_time": "2024-01-02",
            "exit_price": 103,
            "exit_reason": "TARGET1_HIT",
            "r_multiple": 1.5,
            "setup_score_at_entry": 7.5,
            "regime_at_entry": "NORMAL",
            "holding_bars": 1
        })
        logger.save()

        assert os.path.exists(os.path.join(tmpdir, "audit_log.json"))
        assert os.path.exists(os.path.join(tmpdir, "trade_log.csv"))
