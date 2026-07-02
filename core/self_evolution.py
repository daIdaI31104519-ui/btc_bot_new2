# core/self_evolution.py

import sqlite3
import os

BASE = os.path.dirname(__file__)

MARKET_MEMORY_DB = os.path.join(
    BASE,
    "..",
    "database",
    "market_memory.db"
)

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


def self_evolution():

    print("\n========== SELF EVOLUTION ==========")

    # -----------------------------
    # Market Memory
    # -----------------------------
    if os.path.exists(MARKET_MEMORY_DB):

        conn = sqlite3.connect(MARKET_MEMORY_DB)

        memory = conn.execute(
            "SELECT COUNT(*) FROM memory"
        ).fetchone()[0]

        conn.close()

    else:

        memory = 0

    # -----------------------------
    # Edge Registry
    # -----------------------------
    if os.path.exists(EDGE_DB):

        conn = sqlite3.connect(EDGE_DB)

        edges = conn.execute(
            "SELECT COUNT(*) FROM edge_registry"
        ).fetchone()[0]

        conn.close()

    else:

        edges = 0

    # -----------------------------
    # Failure Museum
    # -----------------------------
    if os.path.exists(FAIL_DB):

        conn = sqlite3.connect(FAIL_DB)

        failures = conn.execute(
            "SELECT COUNT(*) FROM failure_museum"
        ).fetchone()[0]

        conn.close()

    else:

        failures = 0

    print(f"Market Memory : {memory}")
    print(f"Edge Registry : {edges}")
    print(f"Failure Museum: {failures}")

    print("\n===== NEXT TARGET =====")

    if memory < 300:

        print("Collect more market memory.")

    elif edges < 20:

        print("Discover new profitable DNA.")

    elif failures < 20:

        print("Collect more failure cases.")

    else:

        print("Ready for automatic retraining.")

    print("===================================")


if __name__ == "__main__":

    self_evolution()