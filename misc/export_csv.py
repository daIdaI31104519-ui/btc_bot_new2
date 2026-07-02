import sqlite3
import pandas as pd
import os

DB_PATH = os.path.join(
    os.path.dirname(__file__),
    "trading.db"
)

OUTPUT = "train_data.csv"

# =========================
# 必須列
# =========================
REQUIRED_COLS = [

    "prob",
    "target",

    "volatility",
    "trend_strength",

    "atr_ratio",

    "price_change",

    "fear_greed",

    "funding",

    "open_interest",

    "oi_change",
]

# =========================
# 作成
# =========================
def create_train_data():

    conn = sqlite3.connect(DB_PATH)

    df = pd.read_sql(
        "SELECT * FROM trades ORDER BY time ASC",
        conn
    )

    conn.close()

    # =========================
    # データ確認
    # =========================
    if len(df) == 0:

        print("❌ trades空")

        return

    # =========================
    # 基本フィルター
    # =========================
    df = df[df["pnl"].notna()]

    df = df[df["signal"] != "NONE"]

    # =========================
    # 必須列補完
    # =========================
    for col in REQUIRED_COLS:

        if col not in df.columns:
            df[col] = 0

    # =========================
    # 数値変換
    # =========================
    for col in df.columns:

        if col not in ["time", "signal"]:

            df[col] = pd.to_numeric(
                df[col],
                errors="coerce"
            )

    # =========================
    # 必須列だけチェック
    # =========================
    df = df.dropna(
        subset=REQUIRED_COLS
    )

    # =========================
    # 外れ値除去
    # =========================
    df = df[df["prob"].between(0, 1)]

    df = df[df["pnl"].abs() < 0.2]

    # =========================
    # 重複削除
    # =========================
    if "time" in df.columns:

        df = df.drop_duplicates(
            subset=["time"]
        )

    # =========================
    # 最終確認
    # =========================
    print(
        "📊 データ数:",
        len(df)
    )

    print(
        "🎯 勝率:",
        round(df["target"].mean(), 3)
    )

    # =========================
    # 保存
    # =========================
    df.to_csv(
        OUTPUT,
        index=False
    )

    print(
        "✅ train_data.csv 作成完了:",
        len(df)
    )

# =========================
# 実行
# =========================
if __name__ == "__main__":

    create_train_data()