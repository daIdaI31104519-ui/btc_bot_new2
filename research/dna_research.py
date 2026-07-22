# research/dna_research.py

import sqlite3
import os
import pandas as pd

BASE = os.path.dirname(__file__)

DB = os.path.join(
    BASE,
    "..",
    "database",
    "market_dna.db"
)

def research_dna():

    conn = sqlite3.connect(DB)

    df = pd.read_sql(
        "SELECT * FROM dna",
        conn
    )

    conn.close()

    if len(df) == 0:

        print("DNAデータなし")

        return

    # ==========================
    # DNAグループ化
    # ==========================

    cols = [

        "trend",
        "fear",
        "funding",
        "oi",
        "orderbook",
        "volatility"

    ]

    result = []

    grouped = df.groupby(cols)

    for dna, g in grouped:

        trades = len(g)

        wins = (g["pnl"] > 0).sum()

        winrate = wins / trades

        avg = g["pnl"].mean()

        profit = g[g["pnl"] > 0]["pnl"].sum()

        loss = abs(
            g[g["pnl"] < 0]["pnl"].sum()
        )

        if loss == 0:

            pf = 999

        else:

            pf = profit / loss

        result.append({

            "dna": dna,

            "trades": trades,

            "winrate": round(
                winrate,
                3
            ),

            "pf": round(
                pf,
                3
            ),

            "avg": round(
                avg,
                5
            )

        })

    result = sorted(

        result,

        key=lambda x: x["pf"],

        reverse=True

    )

    print()

    print("=" * 70)

    print("DNA RESEARCH")

    print("=" * 70)

    for r in result[:30]:

        print()

        print("DNA")

        print(r["dna"])

        print("Trades :", r["trades"])

        print("WinRate:", r["winrate"])

        print("PF     :", r["pf"])

        print("AVG    :", r["avg"])


if __name__ == "__main__":

    research_dna()