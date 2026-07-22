#create_train_data.py
import sqlite3
import pandas as pd
import numpy as np
import os

from database.config import TRADES_DB
# =========================
# DB
# =========================
DB_PATH = TRADES_DB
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
df = df[df["signal"].isin(["BUY","SELL"])]


# =========================
# 🔥 必須列チェック
# =========================
required_cols = [

    "prob",

    "target",

    "trend_strength",

    "atr_ratio",

    "trend_direction",

    "fear_greed",

    "funding",

    "orderbook_imbalance"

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

    "trade_id",

    "saved_at",

    "time",

    "signal",

    "reason",

    "exit_reason",

    "trade_type",

    "meeting",

    "expectation",

    "dna",

    "bot_version",

    "regime",

    "whale",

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
if len(df)==0:

    raise Exception("❌ 学習データがありません")

print(
    "勝率:",
    round(df["target"].mean(),3)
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
print()

print("BUY :", (df["target"]==1).sum())

print("SELL :", (df["target"]==0).sum())
print()

print("Total :",len(df))
before=len(df)

df=df.drop_duplicates()

print(
    "Duplicates Removed:",
    before-len(df)
)
print()

print()

print("===== SAMPLE =====")

print(df.head())

df = df.sample(
    frac=1,
    random_state=42
).reset_index(drop=True)
# =========================
# 保存
# =========================
CSV_PATH = os.path.abspath(
    os.path.join(
        os.path.dirname(__file__),
        "..",
        "train_data.csv"
    )
)
print("\n===== TRAIN DATA =====")

print("Rows :", len(df))

print("Columns :", len(df.columns))

print(df.columns.tolist())
df.to_csv(
    CSV_PATH,
    index=False
)

print("Saved:", CSV_PATH)

print()

print("="*70)

print("TRAIN DATA COMPLETE")

print("="*70)

print("Saved :",CSV_PATH)

print("Rows :",len(df))

print("Columns :",len(df.columns))