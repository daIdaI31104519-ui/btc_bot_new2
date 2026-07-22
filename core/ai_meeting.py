# core/ai_meeting.py

def ai_meeting(

    ai_prob,
    expectation,
    regime,
    whale,
    risk,
    balance

):

    print("\n===== AI MEETING =====")

    votes = []

    score = 0

    # =========================
    # AI
    # =========================
    if ai_prob >= 0.60:

        votes.append("AI BUY")

        score += 2

    elif ai_prob <= 0.40:

        votes.append("AI SELL")

        score -= 2

    else:

        votes.append("AI WAIT")

    # =========================
    # Expectation
    # =========================
    if expectation["signal"] == "BUY":

        votes.append("EXPECT BUY")

        score += 3

    elif expectation["signal"] == "SELL":

        votes.append("EXPECT SELL")

        score -= 3

    else:

        votes.append("EXPECT WAIT")

    # =========================
    # Regime
    # =========================
    if regime == "bull":

        votes.append("REGIME BULL")

        score += 1

    elif regime == "bear":

        votes.append("REGIME BEAR")

        score -= 1

    else:

        votes.append("REGIME RANGE")

    # =========================
    # Whale
    # =========================
    if whale == "new_longs":

        votes.append("WHALE BUY")

        score += 2

    elif whale == "new_shorts":

        votes.append("WHALE SELL")

        score -= 2

    else:

        votes.append("WHALE NEUTRAL")

    # =========================
    # Risk
    # =========================
    if not risk.can_trade(balance):

        votes.append("RISK STOP")

        print(votes)

        return {

            "signal": "WAIT",

            "score": score,

            "reason": votes

        }

    # =========================
    # Final
    # =========================
    if score >= 4:

        signal = "BUY"

    elif score <= -4:

        signal = "SELL"

    else:

        signal = "WAIT"

    print("Votes :", votes)

    print("Score :", score)

    print("Final :", signal)

    return {

        "signal": signal,

        "score": score,

        "reason": votes

    }