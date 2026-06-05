import pandas as pd

from market_state_gate import MarketStateGate
from setup_scorer import SetupScorer
from entry_engine import EntryEngine
from risk_levels import RiskLevels
from invalidation_engine import InvalidationEngine
from audit_logger import AuditLogger


class Backtester:

    def __init__(self, config):

        self.config = config
        self.logger = AuditLogger()
        self.entry_engine = EntryEngine(config)
        self.scorer = SetupScorer(config["score_weights"])

        self.trade_id = 0
        self.active_trade = None

        self.setup_active = False
        self.breakout_index = None
        self.breakout_level = None
        self.entry_expiry_index = None
        self.reentry_count = 0
        self.is_reentry_setup = False
        self.reentry_allowed_from_index = None

        self.trade_results = []
        self.holding_bars = []

        self.stats = {
            "bars_processed": 0,
            "breakouts": 0,
            "retests": 0,
            "entries": 0,
            "re_entries": 0,
            "rejections": 0,
            "invalidations": 0,
            "entry_expired": 0,
            "target1_hits": 0,
            "target2_hits": 0,
            "stop_hits": 0,
            "time_exits": 0,
            "data_end_exits": 0,
            "closed_trades": 0,
            "gross_R": 0.0
        }

    def run(self, dataframe):

        dataframe = dataframe.copy()

        dataframe["timestamp"] = pd.to_datetime(
            dataframe["timestamp"]
        )

        dataframe = dataframe.sort_values(
            "timestamp"
        ).reset_index(drop=True)

        breakout_window = self.config["lookback"]["breakout_window"]
        volume_window = self.config["lookback"]["volume_window"]

        dataframe["prev_breakout_high"] = (
            dataframe["high"]
            .rolling(breakout_window)
            .max()
            .shift(1)
        )

        dataframe["avg_volume"] = (
            dataframe["volume"]
            .rolling(volume_window, min_periods=1)
            .mean()
            .shift(1)
        )

        dataframe["avg_volume"] = dataframe["avg_volume"].fillna(
            dataframe["volume"]
        )

        for index, row in dataframe.iterrows():

            self.stats["bars_processed"] += 1

            score = self.scorer.calculate(row)

            self.logger.log_score({
                "timestamp": row["timestamp"],
                **score
            })

            if self.active_trade is not None:
                self._process_active_trade(index, row)

                if self.active_trade is not None:
                    continue

                if self.setup_active:
                    continue

            gate = MarketStateGate.evaluate(row)

            if not gate["allowed"]:
                self.logger.log_audit({
                    "timestamp": str(row["timestamp"]),
                    "event": "MARKET_STATE_BLOCKED",
                    "reason_codes": gate["reasons"]
                })
                continue

            if self.setup_active:
                self._process_active_setup(
                    index,
                    row,
                    score,
                    gate
                )
                continue

            breakout = self.entry_engine.detect_breakout(
                row["close"],
                row["prev_breakout_high"]
            )

            if breakout:
                self._activate_new_setup(index, row, row["prev_breakout_high"])
                continue

        if self.active_trade is not None:
            last_row = dataframe.iloc[-1]
            self._close_trade(
                len(dataframe) - 1,
                last_row,
                "DATA_END_EXIT",
                last_row["close"]
            )
            self.stats["data_end_exits"] += 1

        self._finalize_summary()
        self.logger.save()

    def _activate_new_setup(self, index, row, breakout_level):

        self.setup_active = True
        self.breakout_index = index
        self.breakout_level = breakout_level
        self.entry_expiry_index = index + self.config["ttl"]["entry_expiry_bars"]
        self.reentry_count = 0
        self.is_reentry_setup = False
        self.reentry_allowed_from_index = None

        self.entry_engine.set_breakout(
            breakout_level,
            row["atr_14"]
        )

        self.stats["breakouts"] += 1

        zone = self.entry_engine.get_retest_zone()

        self.logger.log_audit({
            "timestamp": str(row["timestamp"]),
            "event": "BREAKOUT_DETECTED",
            "breakout_level": round(breakout_level, 4),
            "retest_zone_low": zone["retest_zone_low"],
            "retest_zone_high": zone["retest_zone_high"],
            "entry_expiry_index": self.entry_expiry_index,
            "reason_codes": ["CLOSE_ABOVE_PREVIOUS_20_BAR_HIGH"]
        })

    def _activate_reentry_setup(self, index, row, previous_trade):

        self.setup_active = True
        self.breakout_index = previous_trade["breakout_index"]
        self.breakout_level = previous_trade["breakout_level"]
        self.entry_expiry_index = previous_trade["entry_expiry_index"]
        self.reentry_count = previous_trade["reentry_count"] + 1
        self.is_reentry_setup = True
        self.reentry_allowed_from_index = index + 1

        self.entry_engine.set_breakout(
            self.breakout_level,
            row["atr_14"]
        )

        self.logger.log_audit({
            "timestamp": str(row["timestamp"]),
            "event": "RE_ENTRY_ARMED",
            "breakout_level": round(self.breakout_level, 4),
            "reentry_count": self.reentry_count,
            "reason_codes": ["PREVIOUS_TRADE_STOPPED_OR_EXPIRED"]
        })

    def _process_active_setup(
        self,
        index,
        row,
        score,
        gate
    ):

        if self.reentry_allowed_from_index is not None and index < self.reentry_allowed_from_index:
            return

        invalid, reason = InvalidationEngine.check(
            row,
            self.breakout_level
        )

        if invalid:
            self.stats["invalidations"] += 1
            self.logger.log_audit({
                "timestamp": str(row["timestamp"]),
                "event": "SETUP_INVALIDATED",
                "breakout_level": round(self.breakout_level, 4),
                "reason_codes": [reason]
            })
            self._clear_setup()
            return

        if index > self.entry_expiry_index:
            self.stats["entry_expired"] += 1
            self.logger.log_audit({
                "timestamp": str(row["timestamp"]),
                "event": "ENTRY_TTL_EXPIRED",
                "breakout_level": round(self.breakout_level, 4),
                "reason_codes": ["ENTRY_NOT_ACCEPTED_WITHIN_TTL"]
            })
            self._clear_setup()
            return

        if index == self.breakout_index:
            return

        retest = self.entry_engine.check_retest(
            row["low"],
            row["high"]
        )

        if not retest:
            return

        self.stats["retests"] += 1

        volume_ratio = (
            row["volume"] / row["avg_volume"]
            if row["avg_volume"] != 0
            else 1.0
        )

        accepted, rejection_reasons = self.entry_engine.acceptance_check(
            row,
            volume_ratio,
            score,
            gate
        )

        if not accepted:
            self.stats["rejections"] += 1
            self.logger.log_audit({
                "timestamp": str(row["timestamp"]),
                "event": "ENTRY_REJECTED",
                "breakout_level": round(self.breakout_level, 4),
                "volume_ratio": round(volume_ratio, 4),
                "setup_score": score["total_score"],
                "reason_codes": rejection_reasons
            })
            return

        zone = self.entry_engine.get_retest_zone()

        risk = RiskLevels.calculate(
            entry_price=row["close"],
            atr=row["atr_14"],
            retest_zone_low=zone["retest_zone_low"],
            atr_multiplier=self.config["stop_loss"]["atr_multiplier"],
            target1_multiple=self.config["targets"][0]["multiple"],
            target2_multiple=self.config["targets"][1]["multiple"]
        )

        if risk is None:
            self.stats["rejections"] += 1
            self.logger.log_audit({
                "timestamp": str(row["timestamp"]),
                "event": "ENTRY_REJECTED",
                "reason_codes": ["NON_POSITIVE_R"]
            })
            return

        self.trade_id += 1
        entry_type = "RE_ENTRY" if self.is_reentry_setup else "RETEST_ACCEPTANCE"

        self.active_trade = {
            "trade_id": self.trade_id,
            "entry_index": index,
            "entry_time": row["timestamp"],
            "entry_type": entry_type,
            "entry_price": risk["entry_price"],
            "stop_loss": risk["stop_loss"],
            "target1": risk["target1"],
            "target2": risk["target2"],
            "R": risk["R"],
            "setup_score_at_entry": score["total_score"],
            "regime_at_entry": row["regime"],
            "breakout_index": self.breakout_index,
            "breakout_level": self.breakout_level,
            "entry_expiry_index": self.entry_expiry_index,
            "reentry_count": self.reentry_count
        }

        self.stats["entries"] += 1
        if self.is_reentry_setup:
            self.stats["re_entries"] += 1

        self.logger.log_entry_intent({
            "trade_id": self.trade_id,
            "timestamp": row["timestamp"],
            "entry_type": entry_type,
            "breakout_level": round(self.breakout_level, 4),
            "retest_zone_low": zone["retest_zone_low"],
            "retest_zone_high": zone["retest_zone_high"],
            "retest_midpoint": zone["retest_midpoint"],
            "entry_price": risk["entry_price"],
            "stop_loss": risk["stop_loss"],
            "target1": risk["target1"],
            "target2": risk["target2"],
            "setup_score": score["total_score"],
            "reason_codes": "ALL_CONDITIONS_MET"
        })

        self.logger.log_audit({
            "timestamp": str(row["timestamp"]),
            "event": "ENTRY_ACCEPTED",
            "trade_id": self.trade_id,
            "entry_type": entry_type,
            "entry_price": risk["entry_price"],
            "reason_codes": ["ALL_CONDITIONS_MET"]
        })

        self._clear_setup(keep_breakout_state_for_trade=True)

    def _process_active_trade(self, index, row):

        trade = self.active_trade

        if index == trade["entry_index"]:
            return

        invalid, reason = InvalidationEngine.check(
            row,
            trade["breakout_level"]
        )

        if invalid:
            self.stats["invalidations"] += 1
            self._close_trade(
                index,
                row,
                f"INVALIDATION_{reason}",
                row["close"]
            )
            return

        holding_bars = index - trade["entry_index"]

        if row["low"] <= trade["stop_loss"]:
            self.stats["stop_hits"] += 1
            self._close_trade(
                index,
                row,
                "STOP_HIT",
                trade["stop_loss"]
            )
            return

        if row["high"] >= trade["target2"]:
            self.stats["target2_hits"] += 1
            self._close_trade(
                index,
                row,
                "TARGET2_HIT",
                trade["target2"]
            )
            return

        if row["high"] >= trade["target1"]:
            self.stats["target1_hits"] += 1
            self._close_trade(
                index,
                row,
                "TARGET1_HIT",
                trade["target1"]
            )
            return

        if holding_bars >= self.config["ttl"]["trade_expiry_bars"]:
            self.stats["time_exits"] += 1
            self._close_trade(
                index,
                row,
                "TIME_EXIT",
                row["close"]
            )
            return

    def _close_trade(self, index, row, reason, exit_price):

        trade = self.active_trade
        holding_bars = index - trade["entry_index"]

        r_multiple = round(
            (exit_price - trade["entry_price"]) / trade["R"],
            4
        )

        self.stats["closed_trades"] += 1
        self.stats["gross_R"] += r_multiple
        self.trade_results.append(r_multiple)
        self.holding_bars.append(holding_bars)

        self.logger.log_trade({
            "trade_id": trade["trade_id"],
            "entry_time": trade["entry_time"],
            "entry_type": trade["entry_type"],
            "entry_price": trade["entry_price"],
            "stop_loss": trade["stop_loss"],
            "target1": trade["target1"],
            "target2": trade["target2"],
            "exit_time": row["timestamp"],
            "exit_price": round(exit_price, 4),
            "exit_reason": reason,
            "r_multiple": r_multiple,
            "setup_score_at_entry": trade["setup_score_at_entry"],
            "regime_at_entry": trade["regime_at_entry"],
            "holding_bars": holding_bars
        })

        self.logger.log_audit({
            "timestamp": str(row["timestamp"]),
            "event": "TRADE_CLOSED",
            "trade_id": trade["trade_id"],
            "exit_reason": reason,
            "r_multiple": r_multiple,
            "reason_codes": [reason]
        })

        should_arm_reentry = (
            self.config["re_entry"].get("allowed", False)
            and trade["reentry_count"] < self.config["re_entry"].get("max_count", 0)
            and reason in ["STOP_HIT", "TIME_EXIT"]
            and index <= trade["entry_expiry_index"]
        )

        previous_trade = trade
        self.active_trade = None

        if should_arm_reentry:
            self._activate_reentry_setup(index, row, previous_trade)

    def _clear_setup(self, keep_breakout_state_for_trade=False):

        self.setup_active = False
        self.breakout_index = None
        self.breakout_level = None
        self.entry_expiry_index = None
        self.is_reentry_setup = False
        self.reentry_allowed_from_index = None

        if not keep_breakout_state_for_trade:
            self.entry_engine.clear()

    def _finalize_summary(self):

        closed_trades = self.stats["closed_trades"]
        wins = len([result for result in self.trade_results if result > 0])
        losses = len([result for result in self.trade_results if result <= 0])

        if closed_trades > 0:
            average_r = self.stats["gross_R"] / closed_trades
            win_rate = wins / closed_trades
            average_holding_bars = sum(self.holding_bars) / len(self.holding_bars)
        else:
            average_r = 0.0
            win_rate = 0.0
            average_holding_bars = 0.0

        positive_r = sum(result for result in self.trade_results if result > 0)
        negative_r = abs(sum(result for result in self.trade_results if result <= 0))

        if negative_r > 0:
            profit_factor = positive_r / negative_r
        elif positive_r > 0:
            profit_factor = "inf"
        else:
            profit_factor = 0.0

        cumulative = 0.0
        peak = 0.0
        max_drawdown = 0.0

        for result in self.trade_results:
            cumulative += result
            peak = max(peak, cumulative)
            drawdown = peak - cumulative
            max_drawdown = max(max_drawdown, drawdown)

        summary = {
            **self.stats,
            "total_trades": closed_trades,
            "wins": wins,
            "losses": losses,
            "win_rate": round(win_rate, 4),
            "average_R": round(average_r, 4),
            "gross_R": round(self.stats["gross_R"], 4),
            "max_drawdown_in_R": round(max_drawdown, 4),
            "expected_value_in_R": round(average_r, 4),
            "profit_factor": profit_factor if profit_factor == "inf" else round(profit_factor, 4),
            "average_holding_bars": round(average_holding_bars, 2),
            "breakout_window": self.config["lookback"]["breakout_window"],
            "volume_window": self.config["lookback"]["volume_window"]
        }

        self.logger.set_summary(summary)
