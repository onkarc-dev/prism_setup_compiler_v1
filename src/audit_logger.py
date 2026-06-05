import csv
import json
import os


class AuditLogger:

    def __init__(self, output_dir="outputs"):

        self.output_dir = output_dir
        self.audit_logs = []
        self.trade_logs = []
        self.score_logs = []
        self.entry_intent_logs = []
        self.summary = {}

        os.makedirs(
            self.output_dir,
            exist_ok=True
        )

    def log_audit(self, event):
        self.audit_logs.append(event)

    def log_trade(self, trade):
        self.trade_logs.append(trade)

    def log_score(self, score):
        self.score_logs.append(score)

    def log_entry_intent(self, entry):
        self.entry_intent_logs.append(entry)

    def set_summary(self, summary):
        self.summary = summary

    def save(self):

        self._write_json(
            "audit_log.json",
            self.audit_logs
        )

        self._write_json(
            "backtest_summary.json",
            self.summary
        )

        self._write_csv(
            "trade_log.csv",
            self.trade_logs,
            [
                "trade_id",
                "entry_time",
                "entry_type",
                "entry_price",
                "stop_loss",
                "target1",
                "target2",
                "exit_time",
                "exit_price",
                "exit_reason",
                "r_multiple",
                "setup_score_at_entry",
                "regime_at_entry",
                "holding_bars"
            ]
        )

        self._write_csv(
            "entry_intent_log.csv",
            self.entry_intent_logs,
            [
                "trade_id",
                "timestamp",
                "entry_type",
                "breakout_level",
                "retest_zone_low",
                "retest_zone_high",
                "retest_midpoint",
                "entry_price",
                "stop_loss",
                "target1",
                "target2",
                "setup_score",
                "reason_codes"
            ]
        )

        self._write_csv(
            "setup_score_log.csv",
            self.score_logs,
            [
                "timestamp",
                "structure",
                "positioning",
                "regime",
                "microstructure",
                "interaction",
                "total_score",
                "tier"
            ]
        )

    def _write_json(self, filename, records):

        path = os.path.join(
            self.output_dir,
            filename
        )

        with open(
            path,
            "w",
            encoding="utf-8"
        ) as file:
            json.dump(
                records,
                file,
                indent=4,
                default=str
            )

    def _write_csv(self, filename, records, fieldnames):

        path = os.path.join(
            self.output_dir,
            filename
        )

        with open(
            path,
            "w",
            newline="",
            encoding="utf-8"
        ) as file:

            writer = csv.DictWriter(
                file,
                fieldnames=fieldnames,
                extrasaction="ignore"
            )

            writer.writeheader()

            if records:
                writer.writerows(records)