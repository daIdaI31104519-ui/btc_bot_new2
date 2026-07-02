# =========================================
# entry_engine.py
# =========================================

import time

# =========================================
# ENTRY
# =========================================
def execute_entry(

    position,
    signal,
    market,
    last_entry_time,
    min_entry_interval=300

):

    # =====================================
    # 既にポジション有
    # =====================================
    if position is not None:

        return (
            position,
            None,
            None,
            last_entry_time
        )

    # =====================================
    # signalなし
    # =====================================
    if signal is None:

        return (
            position,
            None,
            None,
            last_entry_time
        )

    # =====================================
    # ENTRY間隔制限
    # =====================================
    now = time.time()

    if (
        now - last_entry_time
        < min_entry_interval
    ):

        print("⚠️ entry cooldown")

        return (
            position,
            None,
            None,
            last_entry_time
        )

    # =====================================
    # ENTRY実行
    # =====================================
    entry_price = market["close"]

    entry_time = now

    position = signal

    last_entry_time = now

    print(
        "🚀 ENTRY",
        position,
        round(entry_price, 2)
    )

    return (
        position,
        entry_price,
        entry_time,
        last_entry_time
    )