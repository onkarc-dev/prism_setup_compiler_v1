class SetupScorer:

    def __init__(self, weights):
        total = sum(weights.values())
        if total == 100:
            self.weights = {
                key: value / 100.0
                for key, value in weights.items()
            }
        else:
            self.weights = weights

    def calculate(self, row):

        structure_scores = {
            "HIGH_QUALITY": 8,
            "NORMAL": 6,
            "POOR": 3
        }

        structure = structure_scores.get(
            row.get("microstructure_state", "NORMAL"),
            5
        )

        positioning = min(
            max(row.get("liquidity_score", 0.0) * 10, 0),
            10
        )

        regime_scores = {
            "TREND_UP": 10,
            "NORMAL": 8,
            "RANGE": 6,
            "SHOCK": 0
        }

        regime = regime_scores.get(
            row.get("regime", "NORMAL"),
            5
        )

        spread_pct = row.get("spread_pct", 0.50)
        microstructure = max(
            0,
            10 - spread_pct
        )

        alignment = row.get("ipse_alignment", row.get("ipse_alignments", 0))
        interaction = min(
            alignment * 2,
            10
        )

        total_score = (
            structure * self.weights["Structure"]
            + positioning * self.weights["Positioning"]
            + regime * self.weights["Regime"]
            + microstructure * self.weights["Microstructure"]
            + interaction * self.weights["Interaction"]
        )

        if total_score < 5.5:
            tier = "IGNORE"
        elif total_score < 6.5:
            tier = "MINIMUM"
        elif total_score < 7.5:
            tier = "STRONG"
        else:
            tier = "PREMIUM"

        return {
            "structure": round(structure, 2),
            "positioning": round(positioning, 2),
            "regime": round(regime, 2),
            "microstructure": round(microstructure, 2),
            "interaction": round(interaction, 2),
            "total_score": round(total_score, 2),
            "tier": tier
        }
