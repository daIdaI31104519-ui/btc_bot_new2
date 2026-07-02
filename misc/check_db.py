import sqlite3
import pandas as pd

conn = sqlite3.connect("trades.db")

df = pd.read_sql(
    """
    SELECT
        time,
        fear_greed,
        funding,
        open_interest,
        orderbook_imbalance
    FROM market
    ORDER BY time DESC
    LIMIT 10
    """,
    conn
)

print(df)

conn.close()