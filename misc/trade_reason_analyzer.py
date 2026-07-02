# =========================================
# trade_reason_analyzer.py
# =========================================

def analyze_trade_reason(
    features,
    pnl
):

    reasons = []

    # =====================================
    # 勝因
    # =====================================
    if pnl > 0:

        if features.get("short_squeeze", 0) == 1:
            reasons.append("short_squeeze")

        if features.get("trend_direction", 0) == 1:
            reasons.append("uptrend")

        if features.get("fake_breakout", 0) == 0:
            reasons.append("clean_breakout")

    # =====================================
    # 敗因
    # =====================================
    else:

        if features.get("fake_breakout", 0) == 1:
            reasons.append("fake_breakout")

        if features.get("bull_trap", 0) == 1:
            reasons.append("bull_trap")

        if features.get("panic_sell", 0) == 1:
            reasons.append("panic_sell")

        if features.get("trend_direction", 0) == 1:
            reasons.append("against_uptrend")

        if features.get("trend_direction", 0) == -1:
            reasons.append("against_downtrend")

    # =====================================
    # 理由無し対策
    # =====================================
    if len(reasons) == 0:

        if pnl > 0:
            reasons.append("unknown_win")
        else:
            reasons.append("unknown_loss")

    return ",".join(reasons)