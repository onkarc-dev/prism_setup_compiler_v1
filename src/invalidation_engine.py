class InvalidationEngine:

    @staticmethod
    def check(row, breakout_level):

        if row["close"] < breakout_level:
            return True, "CLOSE_BELOW_BREAKOUT"

        if row["regime"] == "SHOCK":
            return True, "REGIME_SHOCK"

        if row["mse_state"] == "TREND_DOWN":
            return True, "MSE_TREND_DOWN"

        if row["mps_state"] == "BLOCK":
            return True, "MPS_BLOCK"

        return False, None
