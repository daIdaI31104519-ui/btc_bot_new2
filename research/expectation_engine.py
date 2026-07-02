# research/expectation_engine.py

import sqlite3
import os
import pandas as pd

BASE = os.path.dirname(__file__)

EDGE_DB = os.path.join(
    BASE,
    "..",
    "database",
    "edge_registry.db"
)

FAIL_DB = os.path.join(
    BASE,
    "..",
    "database",
    "failure_museum.db"
)


def calculate_expectation(dna):

    score = 0

    reason = []

    # =========================
    # Edge Registry
    # =========================
    if os.path.exists(EDGE_DB):

        conn = sqlite3.connect(EDGE_DB)

        edge = pd.read_sql(
            "SELECT * FROM edge_registry",
            conn
        )

        conn.close()

        for _, row in edge.iterrows():

            if (

                row["trend"] == dna["trend"]
                and
                row["fear"] == dna["fear"]
                and
                row["funding"] == dna["funding"]
                and
                row["oi"] == dna["oi"]
                and
                row["orderbook"] == dna["orderbook"]
                and
                row["volatility"] == dna["volatility"]

            ):

                score += row["pf"] * 20

                reason.append(

                    f"EDGE PF={row['pf']}"

                )

    # =========================
    # Failure Museum
    # =========================
    if os.path.exists(FAIL_DB):

        conn = sqlite3.connect(FAIL_DB)

        fail = pd.read_sql(
            "SELECT * FROM failure_museum",
            conn
        )

        conn.close()

        for _, row in fail.iterrows():

            if (

                row["trend"] == dna["trend"]
                and
                row["fear"] == dna["fear"]
                and
                row["funding"] == dna["funding"]
                and
                row["oi"] == dna["oi"]
                and
                row["orderbook"] == dna["orderbook"]
                and
                row["volatility"] == dna["volatility"]

            ):

                score -= abs(row["pf"]) * 20

                reason.append(

                    f"FAIL PF={row['pf']}"

                )

    # =========================
    # 判定
    # =========================

    if score >= 40:

        signal = "BUY"

    elif score <= -40:

        signal = "SELL"

    else:

        signal = "WAIT"

    confidence = min(

        abs(score),

        100

    )

    result = {

        "signal": signal,

        "score": round(score,2),

        "confidence": confidence,

        "reason": reason

    }

    return result


# =========================
# TEST
# =========================
if __name__ == "__main__":

    test = {

        "trend": -35,

        "fear": 18,

        "funding": 6,

        "oi": 0,

        "orderbook": -69,

        "volatility": 0

    }

    print()

    print(calculate_expectation(test))