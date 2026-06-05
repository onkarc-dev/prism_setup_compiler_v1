class MarketStateGate:

    BLOCKED_REGIMES = [
        "SHOCK"
    ]

    BLOCKED_MSE = [
        "TREND_DOWN"
    ]

    BLOCKED_MPS = [
        "BLOCK"
    ]

    @classmethod
    def evaluate(cls, row):

        reasons = []

        if row["regime"] in cls.BLOCKED_REGIMES:
            reasons.append("REGIME_SHOCK")

        if row["mse_state"] in cls.BLOCKED_MSE:
            reasons.append("MSE_TREND_DOWN")

        if row["mps_state"] in cls.BLOCKED_MPS:
            reasons.append("MPS_BLOCK")

        return {
            "allowed": len(reasons) == 0,
            "reasons": reasons
        }
