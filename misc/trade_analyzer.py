import sqlite3
import pandas as pd
import json

import os

DB_PATH = os.path.join(
    os.path.dirname(__file__),
    "analysis.db"
)

# =========================================
# データ読み込み
# =========================================
def load_trades():

    conn = sqlite3.sqlite3.connect(DB_PATH)

    df = pd.read_sql(
        "SELECT * FROM trades ORDER BY time ASC",
        conn
    )

    conn.close()

    return df

# =========================================
# 分析
# =========================================
def analyze(df):

    if len(df) < 30:

        print("❌ データ不足")

        return

    # =========================================
    # 基本
    # =========================================
    print("\n===== 基本 =====")

    winrate = df["target"].mean()

    avg_pnl = df["pnl"].mean()

    print("件数:", len(df))

    print("勝率:", round(winrate, 3))

    print("平均PnL:", round(avg_pnl, 5))

    # =========================================
    # BUY / SELL
    # =========================================
    print("\n===== BUY/SELL =====")

    buy_df = df[df["signal"] == "BUY"]

    sell_df = df[df["signal"] == "SELL"]

    if len(buy_df) > 0:

        print(
            "BUY勝率:",
            round(buy_df["target"].mean(), 3)
        )

    if len(sell_df) > 0:

        print(
            "SELL勝率:",
            round(sell_df["target"].mean(), 3)
        )

    # =========================================
    # 時間分析
    # =========================================
    print("\n===== 時間分析 =====")

    df["time"] = pd.to_datetime(df["time"])

    df["hour"] = df["time"].dt.hour

    hour_stats = df.groupby("hour")["target"].agg(
        ["mean", "count"]
    )

    print(hour_stats)

    # =========================================
    # 曜日分析
    # =========================================
    print("\n===== 曜日分析 =====")

    df["weekday"] = df["time"].dt.weekday

    day_stats = df.groupby("weekday")["target"].agg(
        ["mean", "count"]
    )

    print(day_stats)

    # =========================================
    # 連敗分析
    # =========================================
    print("\n===== 連敗分析 =====")

    streak = 0

    max_streak = 0

    for t in df["target"]:

        if t == 0:

            streak += 1

            max_streak = max(
                max_streak,
                streak
            )

        else:

            streak = 0

    print("最大連敗:", max_streak)

    # =========================================
    # volatility分析
    # =========================================
    print("\n===== volatility =====")

    if "volatility" in df.columns:

        low_vol = df[
            df["volatility"] < 0.002
        ]

        high_vol = df[
            df["volatility"] >= 0.002
        ]

        if len(low_vol) > 0:

            print(
                "低vol勝率:",
                round(low_vol["target"].mean(), 3)
            )

        if len(high_vol) > 0:

            print(
                "高vol勝率:",
                round(high_vol["target"].mean(), 3)
            )

    # =========================================
    # AI反省保存
    # =========================================
    result = {

        "total_trades": int(len(df)),

        "winrate": float(winrate),

        "avg_pnl": float(avg_pnl),

        "max_loss_streak": int(max_streak),
    }

    with open("analysis_result.json", "w") as f:

        json.dump(
            result,
            f,
            indent=4
        )

    print("\n✅ analysis_result.json 保存")

# =========================================
# 実行
# =========================================
def main():

    print("🧠 trade analyzer start")

    df = load_trades()

    analyze(df)

if __name__ == "__main__":

    main()