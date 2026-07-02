#logger.py
import sqlite3
import pandas as pd
import os

# =========================================
# DB
# =========================================
DB_PATH = os.path.join(os.path.dirname(__file__), "trades.db")


# =========================================
# DB接続
# =========================================
def get_conn():

    print("LOGGER DB:", DB_PATH)

    return sqlite3.connect(DB_PATH)

# =========================================
# 保存
# =========================================
def save_trade(
    market,
    features,
    prob,
    signal,
    pnl,
    reason="",
    exit_reason="",
    balance=0,
    trade_type="demo",
):
    row = {
        # =========================================
        # 基本
        # =========================================
        "time": str(market.get("time")),
        "close": float(market.get("close", 0)),
        # =========================================
        # AI
        # =========================================
        "prob": float(prob),
        "signal": str(signal),
        "pnl": float(pnl),
        "balance": float(balance),
        "target": 1 if pnl > 0 else 0,
        # =========================================
        # 理由
        # =========================================
        "reason": str(reason),
        "exit_reason": str(exit_reason),
        # =========================================
        # 種類
        # =========================================
        "trade_type": trade_type,

        **features,
    }

    df = pd.DataFrame([row])

    # =========================================
    # NaN / inf 対策
    # =========================================
    df = df.replace([float("inf"), float("-inf")], 0)

    df = df.fillna(0)

    # =========================================
    # DB保存
    # =========================================
    conn = get_conn()

    try:
        print("\n===== SAVE DEBUG =====")
        print(
            "time:", market["time"],
            "signal:", signal,
            "prob:", prob,
            "pnl:", pnl
        )
        df.to_sql(
            "trades",
            conn,
            if_exists="append",
            index=False
        )

        cursor = conn.cursor()

        cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        )

        print("TABLES:", cursor.fetchall())

        print("✅ trade saved")
        cursor.execute(
            "SELECT COUNT(*) FROM trades"
        )

        print(
            "TRADES COUNT:",
            cursor.fetchone()[0]
        )
    except Exception as e:

        print("❌ save error:", e)
# =========================================
# 旧互換
# =========================================
def save_log(market, features, prob, signal, pnl, balance=0):

    save_trade(
        market=market,
        features=features,
        prob=prob,
        signal=signal,
        pnl=pnl,
        balance=balance,
    )
