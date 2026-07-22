# research/edge_registry.py

import sqlite3
import os
import pandas as pd

BASE = os.path.dirname(__file__)

DNA_DB = os.path.join(
    BASE,
    "..",
    "database",
    "market_dna.db"
)

EDGE_DB = os.path.join(
    BASE,
    "..",
    "database",
    "edge_registry.db"
)


def create_edge_registry():

    # ==========================
    # DNA読込
    # ==========================
    conn = sqlite3.connect(DNA_DB)

    df = pd.read_sql(
        "SELECT * FROM dna",
        conn
    )

    conn.close()

    if len(df) == 0:

        print("DNAデータなし")

        return

    cols = [

        "trend",
        "fear",
        "funding",
        "oi",
        "orderbook",
        "volatility"

    ]

    edges = []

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

        # ======================
        # 採用条件
        # ======================

        if (
            trades >= 20
            and
            pf >= 1.5
            and
            winrate >= 0.60
        ):

            edges.append({

                "trend": dna[0],
                "fear": dna[1],
                "funding": dna[2],
                "oi": dna[3],
                "orderbook": dna[4],
                "volatility": dna[5],

                "trades": trades,
                "winrate": round(winrate,3),
                "pf": round(pf,3),
                "avg": round(avg,5)

            })

    conn = sqlite3.connect(EDGE_DB)

    pd.DataFrame(edges).to_sql(

        "edge_registry",

        conn,

        if_exists="replace",

        index=False

    )

    conn.close()

    print()

    print("="*60)

    print("EDGE REGISTRY")

    print("登録数:",len(edges))

    print("="*60)

    for e in edges:

        print()

        print(e)
# =========================================
# Edge Score
# =========================================
def get_edge_score(dna):

    score = 0

    # ここは今後DBから取得
    if dna.get("trend") == "bull":

        score += 1

    elif dna.get("trend") == "bear":

        score -= 1

    return score

if __name__ == "__main__":

    create_edge_registry()