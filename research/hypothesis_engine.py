# research/hypothesis_engine.py

import sqlite3
import os
import pandas as pd

BASE = os.path.dirname(__file__)

DB = os.path.join(
    BASE,
    "..",
    "database",
    "market_memory.db"
)


def generate_hypotheses():

    print("\n==============================")
    print("HYPOTHESIS ENGINE")
    print("==============================")

    if not os.path.exists(DB):

        print("market_memory.db がありません")

        return

    conn = sqlite3.connect(DB)

    df = pd.read_sql(
        "SELECT * FROM memory",
        conn
    )

    conn.close()

    if len(df) < 30:

        print("データ不足")

        return

    print()

    print("仮説一覧")

    print("--------------------------------")

    # =====================================
    # AI Confidence
    # =====================================

    high = df[df["ai_prob"] >= 0.70]

    if len(high) > 0:

        wr = (
            (high["pnl"] > 0).sum()
            / len(high)
        ) * 100

        print()

        print("【仮説①】")

        print("AI確率70%以上")

        print("勝率", round(wr,2), "%")

    # =====================================
    # BUY
    # =====================================

    buy = df[df["signal"]=="BUY"]

    if len(buy)>0:

        avg = buy["pnl"].mean()

        print()

        print("【仮説②】")

        print("BUY平均利益")

        print(round(avg,5))

    # =====================================
    # SELL
    # =====================================

    sell = df[df["signal"]=="SELL"]

    if len(sell)>0:

        avg = sell["pnl"].mean()

        print()

        print("【仮説③】")

        print("SELL平均利益")

        print(round(avg,5))

    # =====================================
    # WIN
    # =====================================

    win = df[df["result"]=="WIN"]

    print()

    print("【仮説④】")

    print("勝ちトレード")

    print(len(win))

    # =====================================
    # LOSS
    # =====================================

    loss = df[df["result"]=="LOSS"]

    print()

    print("【仮説⑤】")

    print("負けトレード")

    print(len(loss))

    print()

    print("==============================")

    print("仮説生成 完了")

    print("==============================")


if __name__ == "__main__":

    generate_hypotheses()