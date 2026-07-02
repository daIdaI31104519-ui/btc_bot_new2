# research/pattern_discovery.py


import sqlite3
import pandas as pd
import os

BASE = os.path.dirname(__file__)

DB = os.path.join(
    BASE,
    "..",
    "database",
    "market_memory.db"
)


def discover_patterns():

    if not os.path.exists(DB):

        print("market_memory.db がありません")

        return

    conn = sqlite3.connect(DB)

    df = pd.read_sql(
        "SELECT * FROM memory",
        conn
    )

    conn.close()

    if len(df) == 0:

        print("データなし")

        return

    print("\n==============================")
    print("PATTERN DISCOVERY")
    print("==============================")

    # ==========================
    # 勝率
    # ==========================
    win = len(df[df["pnl"] > 0])

    total = len(df)

    print()

    print("総トレード :", total)

    print("勝率 :", round(win / total * 100, 2), "%")

    # ==========================
    # Signal
    # ==========================
    print()

    print("===== SIGNAL =====")

    print(

        df.groupby("signal")["pnl"]

        .agg(["count", "mean", "sum"])

    )

    # ==========================
    # Result
    # ==========================
    print()

    print("===== RESULT =====")

    print(

        df.groupby("result")["pnl"]

        .agg(["count", "mean"])

    )

    # ==========================
    # AI Confidence
    # ==========================
    print()

    print("===== AI =====")

    print(

        df["ai_prob"]

        .describe()

    )

    # ==========================
    # Top5
    # ==========================
    print()

    print("===== BEST TRADES =====")

    print(

        df.sort_values(

            "pnl",

            ascending=False

        )[

            [

                "time",

                "signal",

                "pnl"

            ]

        ].head()

    )

    print()

    print("===== WORST TRADES =====")

    print(

        df.sort_values(

            "pnl"

        )[

            [

                "time",

                "signal",

                "pnl"

            ]

        ].head()

    )


if __name__ == "__main__":

    discover_patterns()