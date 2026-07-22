# =========================================
# Signal Engine Ver3
# =========================================

def generate_signal(

    strategy,
    prob,
    features,
    regime,
    whale,
    expectation,
    monitor,
    risk,
    balance

):

    # =====================================
    # AI Monitor
    # =====================================
    monitor.add_prob(prob)
    monitor.debug()

    if monitor.is_stuck():

        print("⚠️ AI STUCK")

        return None

    # =====================================
    # Risk
    # =====================================
    if not risk.can_trade(balance):

        print("⚠️ RISK STOP")

        return None

    # =====================================
    # SCORE
    # =====================================

    score = 0
    reasons = []

    # =====================================
    # AI
    # =====================================

    if prob >= 0.70:

        score += 4
        reasons.append("AI STRONG BUY")

    elif prob >= 0.60:

        score += 2
        reasons.append("AI BUY")

    elif prob <= 0.30:

        score -= 4
        reasons.append("AI STRONG SELL")

    elif prob <= 0.40:

        score -= 2
        reasons.append("AI SELL")

    # =====================================
    # Expectation
    # =====================================

    if expectation["signal"] == "BUY":

        score += 5
        reasons.append("EXPECT BUY")

    elif expectation["signal"] == "SELL":

        score -= 5
        reasons.append("EXPECT SELL")

    # =====================================
    # Trend
    # =====================================

    trend = features.get("trend_direction", 0)

    if trend == 1:

        score += 2
        reasons.append("UP TREND")

    elif trend == -1:

        score -= 2
        reasons.append("DOWN TREND")

    # =====================================
    # Trend Acceleration
    # =====================================

    accel = features.get("trend_accel", 0)

    if accel > 0:

        score += 1
        reasons.append("ACCEL UP")

    elif accel < 0:

        score -= 1
        reasons.append("ACCEL DOWN")

    # =====================================
    # Regime
    # =====================================

    if regime == "bull":

        score += 2
        reasons.append("BULL")

    elif regime == "bear":

        score -= 2
        reasons.append("BEAR")

    # =====================================
    # Whale
    # =====================================

    if whale == "new_longs":

        score += 2
        reasons.append("WHALE BUY")

    elif whale == "new_shorts":

        score -= 2
        reasons.append("WHALE SELL")

    # =====================================
    # Fear
    # =====================================

    fear = features.get("fear_greed", 0.5)

    if fear < 0.25:

        score += 1
        reasons.append("LOW FEAR")

    elif fear > 0.80:

        score -= 1
        reasons.append("HIGH FEAR")

    # =====================================
    # Pattern
    # =====================================

    if features.get("bull_trap", 0):

        score -= 3
        reasons.append("BULL TRAP")

    if features.get("bear_trap", 0):

        score += 3
        reasons.append("BEAR TRAP")

    if features.get("fake_breakout", 0):

        score -= 2
        reasons.append("FAKE BREAKOUT")

    # =====================================
    # Edge Registry
    # =====================================

    edge = features.get("edge_score", 0)

    score += edge

    if edge > 0:

        reasons.append("EDGE +")

    elif edge < 0:

        reasons.append("EDGE -")

    # =====================================
    # Failure Museum
    # =====================================

    failure = features.get("failure_score", 0)

    score -= failure

    if failure > 0:

        reasons.append("FAILURE WARNING")

    # =====================================
    # Market Memory
    # =====================================

    memory = features.get("memory_score", 0)

    score += memory

    if memory > 0:

        reasons.append("GOOD MEMORY")

    elif memory < 0:

        reasons.append("BAD MEMORY")

    # =====================================
    # Confidence Bonus
    # =====================================

    confidence = abs(prob - 0.5)

    score += confidence * 5

    # =====================================
    # FINAL
    # =====================================

    signal = None

    if score >= 6:

        signal = "BUY"

    elif score <= -6:

        signal = "SELL"

    # =====================================
    # DEBUG
    # =====================================

    print()
    print("=" * 70)
    print("SIGNAL ENGINE VER3")
    print("=" * 70)
    print("AI Prob :", round(prob, 3))
    print("Score   :", round(score, 2))
    print("Signal  :", signal)
    print()

    print("Reasons")

    for r in reasons:

        print("-", r)

    print("=" * 70)

    return signal