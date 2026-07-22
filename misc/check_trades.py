import sqlite3
import pandas as pd
import os

DB_PATH = os.path.abspath(
    os.path.join(
        os.path.dirname(__file__),
        "..",
        "database",
        "trades.db"
    )
)

conn = sqlite3.connect(DB_PATH)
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

    df = pd.read_sql(
        "SELECT * FROM trades ORDER BY time ASC",
        conn
    )

    print("\n📌 カラム一覧")
    print(df.columns.tolist())

    print("\n件数:", len(df))

    if len(df) == 0:

        print("⚠️ trades空")

        return



    try:

        # =========================
        # trades読み込み
        # =========================
        df = pd.read_sql(
            "SELECT * FROM trades ORDER BY time ASC",
            conn
        )

        if len(df) == 0:

            print("⚠️ trades空")

            return

        # =========================
        # 基本情報
        # =========================
        print("\n===== trades =====")

        print("件数:", len(df))

        print("最古:", df["time"].min())

        print("最新:", df["time"].max())

        # =========================
        # 勝率
        # =========================
        if "target" in df.columns:

            winrate = df["target"].mean()

            print("勝率:", round(winrate, 3))

        # =========================
        # signal別
        # =========================
        if "signal" in df.columns:

            print("\n📌 signal別件数")

            print(
                df["signal"].value_counts()
            )

            # =========================
            # BUY / SELL分析
            # =========================
            buy_df = df[df["signal"] == "BUY"]

            sell_df = df[df["signal"] == "SELL"]

            print(
                "\nBUY勝率:",
                round(buy_df["target"].mean(), 3)
            )

            print(
                "SELL勝率:",
                round(sell_df["target"].mean(), 3)
            )

            print(
                "BUY平均PnL:",
                round(buy_df["pnl"].mean(), 5)
            )

            print(
                "SELL平均PnL:",
                round(sell_df["pnl"].mean(), 5)
            )
        wins = df[df["pnl"] > 0]
        losses = df[df["pnl"] <= 0]

        pf = wins["pnl"].sum() / abs(losses["pnl"].sum())

        print("\nPF:", round(pf, 3))
        print("\n===== 高確率だけ =====")

        high = df[
            (df["prob"] >= 0.55)
            |
            (df["prob"] <= 0.45)
        ]

        print("件数:", len(high))

        print(
            "勝率:",
            round(high["target"].mean(), 3)
        )

        wins = high[high["pnl"] > 0]
        losses = high[high["pnl"] <= 0]

        pf = wins["pnl"].sum() / abs(losses["pnl"].sum())

        print("PF:", round(pf, 3))
        # =========================
        # pnl統計
        # =========================
        if "pnl" in df.columns:

            print("\n📌 pnl")

            print(
                df["pnl"].describe()
            )
        # =========================
        # PF
        # =========================
        wins = df[df["pnl"] > 0]

        losses = df[df["pnl"] <= 0]

        pf = (
            wins["pnl"].sum()
            /
            abs(losses["pnl"].sum())
        )

        print(
            "\nPF:",
            round(pf, 3)
        ) 
        buy_df = df[df["signal"] == "BUY"]
        sell_df = df[df["signal"] == "SELL"]

        print("\nBUY平均prob:",
            round(buy_df["prob"].mean(), 3))

        print("SELL平均prob:",
            round(sell_df["prob"].mean(), 3))
        # 最新5件
        # =========================
        print("\n📌 最新5件")

        show_cols = []

        for c in [
            "time",
            "signal",
            "pnl",
            "prob",
            "target"
        ]:
            if c in df.columns:
                show_cols.append(c)

        print(
            df[show_cols]
            .tail(5)
        )

        # =========================
        # balance確認
        # =========================
        if "balance" in df.columns:

            print(
                "\n💰 最終残高:",
                round(df["balance"].iloc[-1], 2)
            )
            print("\n===== 直近20件 =====")

            recent = df.tail(20)

            wins = recent[recent["pnl"] > 0]
            losses = recent[recent["pnl"] <= 0]

            print(
                "勝率:",
                round(recent["target"].mean(), 3)
            )

            if len(losses) > 0:
                pf = wins["pnl"].sum() / abs(losses["pnl"].sum())
                print("PF:", round(pf, 3))

            print(
                "平均PnL:",
                round(recent["pnl"].mean(), 6)
            )
        mid = df[
            (df["prob"] > 0.45)
            &
            (df["prob"] < 0.55)
        ]

        print("\n===== 曖昧ゾーン =====")

        print("件数:", len(mid))

        print(
            "勝率:",
            round(mid["target"].mean(), 3)
        )

        wins = mid[mid["pnl"] > 0]
        losses = mid[mid["pnl"] <= 0]

        if len(losses) > 0:
            pf = wins["pnl"].sum() / abs(losses["pnl"].sum())
            print("PF:", round(pf, 3))  

        print("\n===== Confidence分析 =====")

        for th in [0.01, 0.02, 0.03, 0.035, 0.04, 0.05]:

            test = df[
                abs(df["prob"] - 0.5) >= th
            ]

            if len(test) < 10:
                continue

            wins = test[test["pnl"] > 0]
            losses = test[test["pnl"] <= 0]

            pf = (
                wins["pnl"].sum()
                /
                abs(losses["pnl"].sum())
            )

            print(
                f"conf={th}",
                "件数:", len(test),
                "勝率:", round(test["target"].mean(), 3),
                "PF:", round(pf, 3)
            )            
        # =========================
        # 重複確認
        # =========================
        dup = (
            df["time"]
            .duplicated()
            .sum()
        )

        print("\n📌 重複時間")

        print(
            df["time"]
            [df["time"].duplicated()]
            .value_counts()
        )
        # =====================================
        # DD
        # =====================================
        equity = (1 + df["pnl"]).cumprod()

        dd = equity / equity.cummax() - 1

        print("\n===== DD =====")
        print(
            "MAX DD:",
            round(dd.min() * 100, 2),
            "%"
        )
        print("\n===== SIGNAL COUNT =====")

        cols = [
            "fake_breakout",
            "bull_trap",
            "bear_trap",
            "panic_sell",
            "liquidity_sweep",
            "short_squeeze"
        ]

        for col in cols:
            print(
                col,
                int(df[col].sum())
            )      
    except Exception as e:

        print("❌ エラー:", e)

    conn.close()

    print("\n✅ チェック完了")


# =========================
# 実行
# =========================
if __name__ == "__main__":

    main()