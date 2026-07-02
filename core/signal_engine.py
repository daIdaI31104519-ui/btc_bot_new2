# =========================================
# signal_engine.py
# =========================================

def generate_signal(

    strategy,
    prob,
    features,
    regime,
    monitor,
    risk,
    balance

):

    signal = None

    # =====================================
    # confidence
    # =====================================
    confidence = abs(prob - 0.5)

    confidence = min(
        confidence,
        0.5
    )

    # =====================================
    # AI Monitor 更新
    # =====================================
    monitor.add_prob(prob)

    monitor.debug()

    # =====================================
    # AI異常
    # =====================================
    if monitor.is_stuck():

        print("⚠️ AI stuck")

        return None

    if monitor.low_confidence():

        print("⚠️ low confidence")

        return None
    # =====================================
    # risk
    # =====================================
    can_trade = risk.can_trade(balance)

    print(
        "RISK CHECK",
        "can_trade:", can_trade
    )

    if not can_trade:

        print("⚠️ risk stop")

        return None
    # =====================================
    # basic signal
    # =====================================
    # =====================================
    # AI signal
    # =====================================

    if prob > strategy["prob"]:

        signal = "BUY"

    elif prob < (1 - strategy["prob"]):

        signal = "SELL"

    else:

        signal = None
    # =====================================
    # confidence filter
    # =====================================
    if confidence < strategy.get(
        "min_confidence",
        0.05
    ):

        signal = None

    # =====================================
    # trend filter
    # =====================================
    trend = features.get(
        "trend_direction",
        0
    )

    trend_accel = features.get(
        "trend_accel",
        0
    )

    if signal == "BUY":

        print(
            "BUY CHECK",
            "trend:", trend,
            "trend_accel:", trend_accel
        )

        if trend != 1:

            print("❌ BUY blocked by trend")

            signal = None

        if trend_accel < 0:

            print("❌ BUY blocked by accel")

            signal = None

    if signal == "SELL":

        print(
            "SELL CHECK",
            "trend:", trend,
            "trend_accel:", trend_accel
        )

        if trend != -1:

            print("❌ SELL blocked by trend")

            signal = None

        if trend_accel > 0:

            print("❌ SELL blocked by accel")

            signal = None



    # =====================================
    # regime filter
    # =====================================
    if regime == "volatile":

        print("⚠️ volatile stop")

        signal = None

    # =====================================
    # 危険pattern filter
    # =====================================
    if signal == "BUY":

        if features.get("bull_trap", 0) == 1:

            signal = None

        if features.get("fake_breakout", 0) == 1:

            signal = None

    if signal == "SELL":

        if features.get("bear_trap", 0) == 1:

            print("❌ SELL blocked by bear_trap")

            signal = None
    print(
        "SIGNAL DEBUG",
        "prob:", round(prob, 3),
        "confidence:", round(confidence, 3),
        "signal:", signal
    )
    # =====================================
    # DEBUG
    # =====================================
    print("\n===== SIGNAL DEBUG =====")
    print(
        "prob:", round(prob, 3),
        "confidence:", round(confidence, 3),
        "trend:", trend,
        "trend_accel:", trend_accel,
        "signal:", signal
    )    
    print("\n===== SIGNAL INPUT =====")
    print("strategy_prob      :", strategy["prob"])
    print("min_confidence     :", strategy.get("min_confidence", 0.05))
    print("regime             :", regime)
    print("bull_trap          :", features.get("bull_trap", 0))
    print("bear_trap          :", features.get("bear_trap", 0))
    print("fake_breakout      :", features.get("fake_breakout", 0))
    print("panic_sell         :", features.get("panic_sell", 0))
    print("liquidity_sweep    :", features.get("liquidity_sweep", 0))
    print("short_squeeze      :", features.get("short_squeeze", 0))
    print("risk_balance       :", balance)
    print("\n===== SIGNAL FILTER RESULT =====")
    print("AI Prob         :", round(prob, 3))
    print("Initial Signal  :", "BUY" if prob > strategy["prob"]
        else "SELL" if prob < (1 - strategy["prob"]) else "NONE")
    print("Trend           :", trend)
    print("Trend Accel     :", trend_accel)
    print("Final Signal    :", signal)

    if signal is None:
        print("Signal blocked by one or more filters.")
    return signal