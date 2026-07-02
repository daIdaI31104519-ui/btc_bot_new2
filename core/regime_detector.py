# =========================================
# regime_detector.py
# =========================================

def detect_regime(features):

    volatility = features.get(
        "volatility",
        0
    )

    trend_strength = features.get(
        "trend_strength",
        0
    )

    atr_ratio = features.get(
        "atr_ratio",
        0
    )

    funding = features.get(
        "funding",
        0
    )

    oi_change = features.get(
        "oi_change",
        0
    )

    orderbook = features.get(
        "orderbook_imbalance",
        0
    )

    fear = features.get(
        "fear_greed",
        0
    )

    trend = features.get(
        "trend_direction",
        0
    )

    trend_accel = features.get(
        "trend_accel",
        0
    )

    # =====================================
    # INPUT DEBUG
    # =====================================
    print("\n===== REGIME INPUT =====")
    print("volatility        :", round(volatility, 6))
    print("trend_strength    :", round(trend_strength, 6))
    print("atr_ratio         :", round(atr_ratio, 6))
    print("funding           :", funding)
    print("oi_change         :", round(oi_change, 6))
    print("orderbook         :", round(orderbook, 6))
    print("fear_greed        :", fear)
    print("trend_direction   :", trend)
    print("trend_accel       :", round(trend_accel, 6))

    # =====================================
    # CONDITION DEBUG
    # =====================================
    print("\n===== REGIME CONDITION =====")
    print("Volatile :", volatility > 0.02)
    print("Trend    :", trend_strength > 0.007)
    print("Range    :", atr_ratio < 0.001)
    print("Funding+ :", funding > 0)
    print("Funding- :", funding < 0)
    print("OI Up    :", oi_change > 0)
    print("OI Down  :", oi_change < 0)
    print("Fear Low :", fear < 0.25)
    print("Fear High:", fear > 0.75)

    # =====================================
    # Regime Detection
    # =====================================
    regime = "normal"

    # 高ボラ
    if volatility > 0.02:
        regime = "volatile"

    # 強い上昇トレンド
    elif (
        trend == 1
        and trend_strength > 0.007
        and trend_accel >= 0
    ):
        regime = "trend"

    # 強い下降トレンド
    elif (
        trend == -1
        and trend_strength < -0.007
        and trend_accel <= 0
    ):
        regime = "downtrend"

    # レンジ
    elif atr_ratio < 0.001:
        regime = "range"

    # パニック相場
    elif fear < 0.15 and volatility > 0.01:
        regime = "panic"

    # 過熱相場
    elif fear > 0.85 and funding > 0:
        regime = "euphoria"

    # =====================================
    # RESULT DEBUG
    # =====================================
    print("\n===== REGIME RESULT =====")
    print("Regime :", regime)

    return regime