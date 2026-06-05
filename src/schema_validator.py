class SchemaValidator:

    REQUIRED_SETUP_FIELDS = [
        "setup_name",
        "setup_type",
        "direction",
        "pod",
        "entry_logic",
        "lookback",
        "stop_loss",
        "targets",
        "score_weights",
        "ttl",
        "re_entry"
    ]

    REQUIRED_ENTRY_LOGIC_FIELDS = [
        "entry_type",
        "retest_zone_factor",
        "close_position_min",
        "score_min",
        "liquidity_min",
        "volume_ratio_min",
        "spread_max_percent"
    ]

    REQUIRED_DATA_COLUMNS = [
        "timestamp",
        "open",
        "high",
        "low",
        "close",
        "volume",
        "vwap",
        "atr_14",
        "spread_pct",
        "liquidity_score",
        "oi",
        "mse_state",
        "regime",
        "ipse_alignment",
        "microstructure_state",
        "mps_state"
    ]

    @classmethod
    def validate_setup(cls, setup_data):

        errors = []
        warnings = []

        for field in cls.REQUIRED_SETUP_FIELDS:
            if field not in setup_data:
                errors.append(f"Missing setup field: {field}")

        if setup_data.get("setup_type") != "Directional":
            errors.append("setup_type must be Directional")

        if setup_data.get("direction") != "Long":
            errors.append("direction must be Long")

        entry_logic = setup_data.get("entry_logic", {})
        for field in cls.REQUIRED_ENTRY_LOGIC_FIELDS:
            if field not in entry_logic:
                errors.append(f"Missing entry_logic field: {field}")

        if entry_logic.get("entry_type") not in ["retest", "Retest", "RETEST"]:
            errors.append("entry_logic.entry_type must be retest")

        score_weights = setup_data.get("score_weights", {})
        total_weight = sum(score_weights.values()) if score_weights else 0

        if abs(total_weight - 100.0) > 0.0001:
            errors.append(
                f"Score weights must sum to 100. Current={total_weight}"
            )

        if setup_data.get("stop_loss", {}).get("atr_multiplier") is None:
            errors.append("stop_loss.atr_multiplier is required")

        targets = setup_data.get("targets", [])
        target_values = [target.get("multiple") for target in targets]

        if target_values != [1.5, 2.5]:
            errors.append("targets must be exactly 1.5R and 2.5R")

        ttl = setup_data.get("ttl", {})
        if ttl.get("entry_expiry_bars") is None:
            errors.append("ttl.entry_expiry_bars is required")

        if ttl.get("trade_expiry_bars") is None:
            errors.append("ttl.trade_expiry_bars is required")

        lookback = setup_data.get("lookback", {})
        if lookback.get("breakout_window") != 20:
            warnings.append(
                "breakout_window differs from specification value 20"
            )

        return {
            "valid": len(errors) == 0,
            "errors": errors,
            "warnings": warnings,
            "checks": {
                "required_fields": "passed" if not errors else "failed",
                "weight_total": total_weight,
                "setup_type": setup_data.get("setup_type"),
                "direction": setup_data.get("direction"),
                "entry_type": entry_logic.get("entry_type"),
                "atr_multiplier_present": setup_data.get("stop_loss", {}).get("atr_multiplier") is not None,
                "ttl_present": bool(ttl),
                "target_values": target_values
            }
        }

    @classmethod
    def validate_market_data(cls, dataframe):

        errors = []
        warnings = []

        for column in cls.REQUIRED_DATA_COLUMNS:
            if column not in dataframe.columns:
                errors.append(f"Missing market data column: {column}")

        if "timestamp" in dataframe.columns and dataframe["timestamp"].duplicated().any():
            warnings.append("Duplicate timestamps detected")

        numeric_columns = [
            "open",
            "high",
            "low",
            "close",
            "volume",
            "vwap",
            "atr_14",
            "spread_pct",
            "liquidity_score",
            "oi"
        ]

        for column in numeric_columns:
            if column in dataframe.columns and dataframe[column].isnull().any():
                errors.append(f"Null values found in numeric column: {column}")

        return {
            "valid": len(errors) == 0,
            "errors": errors,
            "warnings": warnings,
            "rows": len(dataframe),
            "columns": list(dataframe.columns)
        }
