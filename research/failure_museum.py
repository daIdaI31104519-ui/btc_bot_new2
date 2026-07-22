# research/failure_museum.py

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

FAIL_DB = os.path.join(
    BASE,
    "..",
    "database",
    "failure_museum.db"
)


def create_failure_museum():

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

    failures = []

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

        # ==========================
        # Failure条件
        # ==========================

        if (

            trades >= 10

            and

            (
                pf < 0.8
                or
                winrate < 0.40
            )

        ):

            reason = []

            if winrate < 0.40:
                reason.append("Low WinRate")

            if pf < 0.8:
                reason.append("Low PF")

            if avg < 0:
                reason.append("Negative Expectation")

            failures.append({

                "trend": dna[0],
                "fear": dna[1],
                "funding": dna[2],
                "oi": dna[3],
                "orderbook": dna[4],
                "volatility": dna[5],

                "trades": trades,
                "winrate": round(winrate,3),
                "pf": round(pf,3),
                "avg": round(avg,5),

                "reason": ",".join(reason)

            })

    conn = sqlite3.connect(FAIL_DB)

    pd.DataFrame(failures).to_sql(

        "failure_museum",

        conn,

        if_exists="replace",

        index=False

    )

    conn.close()

    print()

    print("=" * 60)
    print("FAILURE MUSEUM")
    print("=" * 60)

    print("登録数:", len(failures))

    print()

    for f in failures:

        print(f)

# =========================================
# Failure Score
# =========================================
def get_failure_score(dna):

    score = 0

    # 将来DB参照
    return score
if __name__ == "__main__":

    create_failure_museum()