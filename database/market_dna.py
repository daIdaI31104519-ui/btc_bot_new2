import sqlite3
import os

DB_PATH = os.path.join(
    os.path.dirname(__file__),
    "market_dna.db"
)


def save_market_dna(dna, pnl, signal):

    conn = sqlite3.connect(DB_PATH)

    conn.execute("""
    CREATE TABLE IF NOT EXISTS dna (

        time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

        trend REAL,
        fear REAL,
        funding REAL,
        oi REAL,
        orderbook REAL,
        volatility REAL,

        signal TEXT,

        pnl REAL
    )
    """)

    conn.execute("""

    INSERT INTO dna(

        trend,
        fear,
        funding,
        oi,
        orderbook,
        volatility,

        signal,

        pnl

    )

    VALUES(?,?,?,?,?,?,?,?)

    """,

    (

        dna["trend"],
        dna["fear"],
        dna["funding"],
        dna["oi"],
        dna["orderbook"],
        dna["volatility"],

        signal,

        pnl

    )

    )

    conn.commit()

    conn.close()