# =========================================
# pattern_detector.py
# =========================================

def detect_patterns(
    market,
    features
):

    result = {}

    close = market.get("close", 0)

    high = market.get("high", close)

    low = market.get("low", close)

    volume = market.get("volume", 0)

    volatility = features.get(
        "volatility",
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

    trend = features.get(
        "trend_direction",
        0
    )

    # =====================================
    # fake breakout
    # =====================================
    result["fake_breakout"] = 0

    if (
        volatility > 0.02
        and trend == 1
        and close < high * 0.995
    ):

        result["fake_breakout"] = 1

    # =====================================
    # bull trap
    # =====================================
    result["bull_trap"] = 0

    if (
        funding > 0.0002
        and trend == 1
        and volatility > 0.015
    ):

        result["bull_trap"] = 1

    # =====================================
    # bear trap
    # =====================================
    result["bear_trap"] = 0

    if (
        funding < -0.01
        and trend == -1
        and volatility > 0.015
    ):

        result["bear_trap"] = 1

    # =====================================
    # panic sell
    # =====================================
    result["panic_sell"] = 0

    if (
        trend == -1
        and volatility > 0.03
    ):

        result["panic_sell"] = 1

    # =====================================
    # liquidity sweep
    # =====================================
    result["liquidity_sweep"] = 0

    if (
        high > close * 1.0015
        and low < close * 0.99
    ):

        result["liquidity_sweep"] = 1

    # =====================================
    # short squeeze
    # =====================================
    result["short_squeeze"] = 0

    if (
        oi_change > 0.002
        and trend == 1
        and volatility > 0.02
    ):

        result["short_squeeze"] = 1
    # =====================================
    # DEBUG
    # =====================================
    print("\n===== PATTERN DEBUG =====")
    print("close:", market.get("close"))
    print("high:", market.get("high"))
    print("low:", market.get("low"))
    print("ema50:", market.get("ema50"))
    print("atr:", market.get("atr"))

    print("price_change:", features.get("price_change"))
    print("volatility:", features.get("volatility"))
    print("trend:", features.get("trend_direction"))
    print("oi_change:", features.get("oi_change"))
    print("funding:", features.get("funding"))

    print("patterns:", result)
    print("\n===== PATTERN CONDITION =====")
    print(
        "FakeBreakout:",
        "vol>", volatility > 0.02,
        "trend==1", trend == 1,
        "close<high*0.995", close < high * 0.995
    )

    print(
        "BullTrap:",
        "funding>0.01", funding > 0.01,
        "trend==1", trend == 1,
        "vol>0.015", volatility > 0.015
    )

    print(
        "BearTrap:",
        "funding<-0.01", funding < -0.01,
        "trend==-1", trend == -1,
        "vol>0.015", volatility > 0.015
    )

    print(
        "PanicSell:",
        "trend==-1", trend == -1,
        "vol>0.03", volatility > 0.03
    )

    print(
        "LiquiditySweep:",
        "high>close*1.01", high > close * 1.01,
        "low<close*0.99", low < close * 0.99
    )

    print(
        "ShortSqueeze:",
        "oi>0.05", oi_change > 0.05,
        "trend==1", trend == 1,
        "vol>0.02", volatility > 0.02
    )
    
    return result