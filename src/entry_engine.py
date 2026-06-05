class EntryEngine:

    def __init__(self, config):

        self.config = config
        self.breakout_level = None
        self.retest_zone_low = None
        self.retest_zone_high = None
        self.retest_midpoint = None

    def set_breakout(
        self,
        breakout_level,
        atr
    ):

        zone_factor = self.config["entry_logic"]["retest_zone_factor"]

        self.breakout_level = breakout_level
        self.retest_zone_low = breakout_level - zone_factor * atr
        self.retest_zone_high = breakout_level + zone_factor * atr
        self.retest_midpoint = (
            self.retest_zone_low + self.retest_zone_high
        ) / 2

    def clear(self):

        self.breakout_level = None
        self.retest_zone_low = None
        self.retest_zone_high = None
        self.retest_midpoint = None

    def detect_breakout(
        self,
        close_price,
        previous_high
    ):

        if previous_high != previous_high:
            return False

        return close_price > previous_high

    def get_retest_zone(self):

        if self.breakout_level is None:
            return None

        return {
            "retest_zone_low": round(self.retest_zone_low, 4),
            "retest_zone_high": round(self.retest_zone_high, 4),
            "retest_midpoint": round(self.retest_midpoint, 4)
        }

    def check_retest(
        self,
        low_price,
        high_price
    ):

        if self.breakout_level is None:
            return False

        return (
            low_price <= self.retest_zone_high
            and high_price >= self.retest_zone_low
        )

    def acceptance_check(
        self,
        row,
        volume_ratio,
        score,
        market_gate
    ):

        if self.breakout_level is None:
            return False, ["NO_ACTIVE_BREAKOUT"]

        reasons = []
        entry_logic = self.config["entry_logic"]

        candle_range = row["high"] - row["low"]
        if candle_range <= 0:
            close_position = 0
        else:
            close_position = (
                row["close"] - row["low"]
            ) / candle_range

        if row["close"] <= self.retest_midpoint:
            reasons.append("CLOSE_NOT_ABOVE_RETEST_MIDPOINT")

        if entry_logic.get("vwap_above", True) and row["close"] <= row["vwap"]:
            reasons.append("CLOSE_NOT_ABOVE_VWAP")

        if close_position < entry_logic["close_position_min"]:
            reasons.append("CLOSE_POSITION_TOO_LOW")

        if score["total_score"] < entry_logic["score_min"]:
            reasons.append("SETUP_SCORE_BELOW_MINIMUM")

        if row["liquidity_score"] < entry_logic["liquidity_min"]:
            reasons.append("LIQUIDITY_BELOW_MINIMUM")

        if volume_ratio < entry_logic["volume_ratio_min"]:
            reasons.append("VOLUME_RATIO_BELOW_MINIMUM")

        if row["spread_pct"] > entry_logic["spread_max_percent"]:
            reasons.append("SPREAD_ABOVE_MAXIMUM")

        if not market_gate["allowed"]:
            reasons.extend(market_gate["reasons"])

        return len(reasons) == 0, reasons
