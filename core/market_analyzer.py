# core/market_analyzer.py

def analyze_market(features):

    score = 0

    # EMA
    if features["trend_direction"] > 0:
        score += 20
    else:
        score -= 20

    # Funding
    if features["funding"] > 0:
        score += 10
    else:
        score -= 10

    # Fear
    if features["fear_greed"] > 0.7:
        score += 5

    elif features["fear_greed"] < 0.3:
        score -= 5

    # OI
    if features["oi_change"] > 0:
        score += 10
    else:
        score -= 10

    # ATR
    if features["atr_ratio"] > 0.005:
        state = "Volatile"
    else:
        state = "Normal"

    if score >= 20:
        phase = "Bull"

    elif score <= -20:
        phase = "Bear"

    else:
        phase = "Range"

    confidence = min(abs(score), 100)

    return {
        "phase": phase,
        "state": state,
        "score": score,
        "confidence": confidence
    }