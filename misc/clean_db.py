#clean_db.py
import sqlite3
import os

from core.analyzer import DB_PATH

MARKET_DB = "market.db"
TRADES_DB = "trades.db"
trades_conn = sqlite3.connect("trades.db")
market_conn = sqlite3.connect("market.db")
# 重複削除
# =========================
def clean_table(conn, table):

    print(f"\n🧹 {table} 重複削除中...")

    cursor = conn.cursor()

    try:

        # =========================
        # 一時テーブル削除
        # =========================
        cursor.execute(
            f"DROP TABLE IF EXISTS {table}_clean"
        )

        # =========================
        # 重複除去テーブル作成
        # =========================
        cursor.execute(f"""
        CREATE TABLE {table}_clean AS

        SELECT *

        FROM {table}

        WHERE rowid IN (

            SELECT MAX(rowid)

            FROM {table}

            GROUP BY time

        )
        """)

        # =========================
        # 元削除
        # =========================
        cursor.execute(
            f"DROP TABLE {table}"
        )

        # =========================
        # rename
        # =========================
        cursor.execute(f"""
        ALTER TABLE {table}_clean
        RENAME TO {table}
        """)

        conn.commit()

        # =========================
        # 件数確認
        # =========================
        cursor.execute(
            f"SELECT COUNT(*) FROM {table}"
        )

        count = cursor.fetchone()[0]

        print(f"✅ {table} 完了")

        print("件数:", count)

    except Exception as e:

        print(f"❌ {table} エラー:", e)

# =========================
# メイン
# =========================
def main():

    # =========================
    # DB存在確認
    # =========================
    if not os.path.exists(DB_PATH):

        print("❌ trading.db が存在しない")

        return

    conn = sqlite3.connect(DB_PATH)

    print("🧹 DB CLEAN START")

    # =========================
    # market
    # =========================
    market_conn = sqlite3.connect(
    os.path.join(
        os.path.dirname(__file__),
        "market.db"
    )
)

    # =========================
    # trades
    # =========================
    trades_conn = sqlite3.connect(
    os.path.join(
        os.path.dirname(__file__),
        "trades.db"
    )
)

# =========================
# 実行
# =========================
if __name__ == "__main__":

    main()