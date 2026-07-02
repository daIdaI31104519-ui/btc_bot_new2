#export_training_data.py
import sqlite3
import pandas as pd
import os

# =========================================
# PATH
# =========================================
BASE_DIR = os.path.dirname(__file__)

DB_PATH = os.path.join(
    BASE_DIR,
    "trades.db"
)

CSV_PATH = os.path.join(
    BASE_DIR,
    "train_data.csv"
)

# =========================================
# EXPORT
# =========================================
def export_training_data():

    if not os.path.exists(DB_PATH):

        print("❌ trades.db が存在しません")
        return

    conn = sqlite3.connect(DB_PATH)

    try:

        df = pd.read_sql(
            """
            SELECT *
            FROM trades
            ORDER BY time ASC
            """,
            conn
        )

        if len(df) == 0:

            print("❌ trades が空です")
            return

        df.to_csv(
            CSV_PATH,
            index=False
        )

        print("✅ train_data.csv 作成完了")

        print("件数:", len(df))

        print("\n📌 カラム一覧")

        print(df.columns.tolist())

    except Exception as e:

        print("❌ export error:", e)

    finally:

        conn.close()

# =========================================
# MAIN
# =========================================
if __name__ == "__main__":

    export_training_data()