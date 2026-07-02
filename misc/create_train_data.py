#create_train_data.py
import sqlite3
import pandas as pd
import numpy as np
import os

# =========================
# DB
# =========================
DB_PATH = os.path.join(
    os.path.dirname(__file__),
    "trades.db"
)

print("DB:", DB_PATH)

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# =========================
# テーブル確認
# =========================
cursor.execute(
    "SELECT name FROM sqlite_master WHERE type='table'"
)

tables = cursor.fetchall()

print("TABLES:", tables)

if "trades" not in [t[0] for t in tables]:
    raise Exception(
        f"❌ tradesテーブル無し: {DB_PATH}"
    )

# =========================
# データ取得
# =========================
df = pd.read_sql(
    "SELECT * FROM trades ORDER BY time ASC",
    conn
)

conn.close()

# =========================
# 基本フィルター
# =========================
df = df[df["pnl"].notna()]
df = df[df["signal"] != "NONE"]

# =========================
# 🔥 必須列チェック
# =========================
required_cols = [
    "prob",
    "target",
    "volatility",
    "trend_strength"
]

df = df.dropna(subset=required_cols)

# =========================
# 🔥 外れ値除去
# =========================
df = df[df["pnl"].abs() < 0.2]

df = df[df["prob"].between(0, 1)]

# =========================
# 🔥 数値型統一
# =========================
exclude_cols = [
    "time",
    "signal",
    "reason",
    "exit_reason",
    "trade_type",
    "regime",
    "whale_signal"
]

for col in df.columns:

    if col not in exclude_cols:

        df[col] = pd.to_numeric(
            df[col],
            errors="coerce"
        )

df = df.dropna(subset=required_cols)
# =========================
# 🔥 最終確認
# =========================
print(
    "勝率:",
    round(df["target"].mean(), 3)
)

# =========================
# ORDERBOOK確認
# =========================
print("\n===== ORDERBOOK DEBUG =====")

if "orderbook_imbalance" in df.columns:

    print(
        df["orderbook_imbalance"]
        .describe()
    )

else:

    print("❌ orderbook_imbalance列なし")

# =========================
# 保存
# =========================
df.to_csv(
    "train_data.csv",
    index=False
)