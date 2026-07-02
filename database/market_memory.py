import sqlite3
import json
import os

DB_PATH = os.path.join(
    os.path.dirname(__file__),
    "market_memory.db"
)


def init_market_memory():

    conn = sqlite3.connect(DB_PATH)

    conn.execute("""
    CREATE TABLE IF NOT EXISTS memory(

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        time TEXT,

        dna TEXT,

        features TEXT,

        expectation TEXT,

        ai_prob REAL,

        signal TEXT,

        price REAL,

        pnl REAL,

        result TEXT

    )
    """)

    conn.commit()
    conn.close()


def save_market_memory(

    market,
    dna,
    features,
    expectation,
    ai_prob,
    signal,
    pnl=0,
    result="WAIT"

):

    conn = sqlite3.connect(DB_PATH)

    conn.execute("""

    INSERT INTO memory(

        time,
        dna,
        features,
        expectation,
        ai_prob,
        signal,
        price,
        pnl,
        result

    )

    VALUES(?,?,?,?,?,?,?,?,?)

    """,(

        str(market["time"]),

        json.dumps(dna),

        json.dumps(features),

        json.dumps(expectation),

        ai_prob,

        signal,

        market["close"],

        pnl,

        result

    ))

    conn.commit()

    conn.close()


init_market_memory()