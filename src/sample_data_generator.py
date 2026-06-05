import pandas as pd


COLUMNS = [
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


def build_sample_market_data():

    rows = []

    def add(
        day,
        open_price,
        high,
        low,
        close,
        volume=8000,
        vwap=None,
        atr_14=2.0,
        spread_pct=0.30,
        liquidity_score=0.80,
        oi=1000,
        mse_state="TREND_UP",
        regime="NORMAL",
        ipse_alignment=3,
        microstructure_state="HIGH_QUALITY",
        mps_state="ALLOW"
    ):

        if vwap is None:
            vwap = round((high + low + close) / 3, 2)

        rows.append({
            "timestamp": pd.Timestamp("2024-01-01") + pd.Timedelta(days=day),
            "open": round(open_price, 2),
            "high": round(high, 2),
            "low": round(low, 2),
            "close": round(close, 2),
            "volume": int(volume),
            "vwap": round(vwap, 2),
            "atr_14": round(atr_14, 2),
            "spread_pct": round(spread_pct, 2),
            "liquidity_score": round(liquidity_score, 2),
            "oi": int(oi),
            "mse_state": mse_state,
            "regime": regime,
            "ipse_alignment": int(ipse_alignment),
            "microstructure_state": microstructure_state,
            "mps_state": mps_state
        })

    # 20 stable bars for the required previous 20-bar high.
    for day in range(20):
        base = 100 + day * 0.05
        add(
            day=day,
            open_price=base,
            high=base + 0.70,
            low=base - 0.70,
            close=base + 0.10,
            volume=8000,
            vwap=base
        )

    # Scenario 1: breakout -> accepted entry -> stop -> one valid re-entry -> target1.
    add(20, 101.00, 103.50, 100.80, 103.00, 11000, 102.20)
    add(21, 102.80, 102.90, 101.40, 102.55, 12500, 102.05)
    add(22, 102.40, 102.70, 99.80, 102.00, 9000, 101.40)
    add(23, 101.10, 102.90, 101.40, 102.65, 13000, 102.05)
    add(24, 102.70, 107.00, 102.30, 106.20, 10000, 105.50)

    # Reset / neutral bars.
    for day in range(25, 30):
        add(day, 105, 106, 103.5, 104.5, 7500, 104.8)

    # Scenario 2: breakout -> retest -> rejection due to volume -> entry TTL expiry.
    add(30, 106.00, 110.00, 105.80, 109.00, 10500, 108.20)
    add(31, 108.80, 109.00, 106.85, 108.50, 5000, 108.10)
    add(32, 108.40, 108.80, 106.90, 108.30, 5200, 108.00)
    add(33, 108.30, 108.70, 107.00, 108.20, 5200, 108.00)
    add(34, 108.20, 108.60, 107.10, 108.10, 5200, 108.00)
    add(35, 108.10, 108.50, 107.20, 108.00, 5200, 108.00)
    add(36, 108.00, 108.40, 107.30, 107.90, 5200, 108.00)

    # Scenario 3: breakout -> invalidation.
    add(37, 109.00, 113.00, 108.70, 112.50, 11000, 111.50)
    add(38, 112.00, 112.20, 108.80, 109.00, 9000, 110.00)

    # Reset / neutral bars.
    for day in range(39, 45):
        add(day, 110, 111, 109, 110, 7600, 110)

    # Scenario 4: breakout -> accepted entry -> time exit/data end if not hit.
    add(45, 112.00, 116.00, 111.80, 115.50, 12000, 114.70)
    add(46, 115.30, 115.80, 113.90, 115.10, 13500, 114.60)

    for day in range(47, 70):
        add(
            day,
            115.00,
            116.00,
            114.00,
            115.20,
            8500,
            115.00
        )

    return pd.DataFrame(rows, columns=COLUMNS)


def write_sample_market_data(path="data/sample_market_data.csv"):

    dataframe = build_sample_market_data()
    dataframe.to_csv(path, index=False)
    return dataframe
