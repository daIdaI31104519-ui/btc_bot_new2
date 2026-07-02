# =========================================
# exit_engine.py
# =========================================

import time

# =========================================
# EXIT判定
# =========================================
def execute_exit(

    position,
    entry_price,
    entry_time,
    market,
    features,
    confidence

):

    # =====================================
    # ポジション無し
    # =====================================
    if position is None:

        return (
            False,
            0,
            None
        )

    # =====================================
    # 現在価格
    # =====================================
    exit_price = market["close"]

    # =====================================
    # pnl
    # =====================================
    if position == "BUY":

        pnl = (
            exit_price - entry_price
        ) / entry_price

    else:

        pnl = (
            entry_price - exit_price
        ) / entry_price

    # =====================================
    # ATR
    # =====================================
    atr_ratio = features.get(
        "atr_ratio",
        0.001
    )

    # =====================================
    # dynamic TP / SL
    # =====================================
    dynamic_tp = (
        atr_ratio
        * (1.5 + confidence * 5)
    )

    dynamic_sl = (
        atr_ratio
        * (1.2 + (1 - confidence) * 3)
    )

    # =====================================
    # hold time
    # =====================================
    # =====================================
    # hold time
    # =====================================
    hold_time = (
        time.time()
        - entry_time
    )

    # 15分
    MAX_HOLD_SECONDS = 900

    print(
        "EXIT DEBUG",
        "pnl:", round(pnl, 5),
        "tp:", round(dynamic_tp, 5),
        "sl:", round(dynamic_sl, 5),
        "hold:", int(hold_time)
    )
    # =====================================
    # EXIT理由
    # =====================================
    exit_reason = None

    should_exit = False
    # =====================================
    # EXIT CONDITION DEBUG
    # =====================================
    print("\n===== EXIT CONDITION =====")
    print("TP Condition :", pnl > dynamic_tp)
    print("SL Condition :", pnl < -dynamic_sl)
    print("TIME Condition :", hold_time > MAX_HOLD_SECONDS)
    print(
        "LOW CONF Condition :",
        confidence < 0.01 and hold_time > 300
    )
    # =====================================
    # 利確
    # =====================================
    if pnl > dynamic_tp:

        should_exit = True

        exit_reason = "take_profit"

    # =====================================
    # 損切
    # =====================================
    if pnl < -dynamic_sl:

        should_exit = True

        exit_reason = "stop_loss"

    # =====================================
    # 時間切れ
    # =====================================
    if hold_time > MAX_HOLD_SECONDS:

        should_exit = True

        exit_reason = "time_exit"

    # =====================================
    # AI弱化
    # =====================================
    if (
        confidence < 0.01
        and hold_time > 300
    ):

        should_exit = True

        exit_reason = "low_confidence"
    # =====================================
    # EXIT DETAIL DEBUG
    # =====================================
    print("\n===== EXIT DETAIL =====")
    print("position:", position)
    print("entry_price:", round(entry_price, 2))
    print("exit_price:", round(exit_price, 2))
    print("price_diff:", round(exit_price - entry_price, 2))
    print("confidence:", round(confidence, 3))
    print("atr_ratio:", round(atr_ratio, 6))
    print("dynamic_tp:", round(dynamic_tp, 6))
    print("dynamic_sl:", round(dynamic_sl, 6))
    print("hold_time(sec):", int(hold_time))
    print("pnl:", round(pnl, 6))

    # =====================================
    # EXIT RESULT
    # =====================================
    print("\n===== EXIT RESULT =====")

    if should_exit:

        print("EXIT : YES")
        print("reason :", exit_reason)

    else:

        print("EXIT : NO")

    print("position :", position)
    print("pnl :", round(pnl, 6))
    print("hold :", int(hold_time))

    return (
        should_exit,
        pnl,
        exit_reason
    )