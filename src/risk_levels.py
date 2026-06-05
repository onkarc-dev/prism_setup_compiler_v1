class RiskLevels:

    @staticmethod
    def calculate(
        entry_price,
        atr,
        retest_zone_low,
        atr_multiplier=1.2,
        target1_multiple=1.5,
        target2_multiple=2.5
    ):

        atr_stop = entry_price - atr * atr_multiplier
        structure_stop = retest_zone_low
        stop_loss = min(
            atr_stop,
            structure_stop
        )

        risk_per_unit = entry_price - stop_loss

        if risk_per_unit <= 0:
            return None

        target1 = entry_price + target1_multiple * risk_per_unit
        target2 = entry_price + target2_multiple * risk_per_unit

        return {
            "entry_price": round(entry_price, 4),
            "stop_loss": round(stop_loss, 4),
            "R": round(risk_per_unit, 4),
            "target1": round(target1, 4),
            "target2": round(target2, 4)
        }
