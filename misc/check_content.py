import sqlite3
import pandas as pd
import os

DB_PATH = os.path.join(
    os.path.dirname(__file__),
    "market.db"
)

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

    print("📊 market中身チェック")

    try:

        # =========================
        # 最新データ取得
        # =========================
        df = pd.read_sql(
            """
            SELECT *
            FROM market
            ORDER BY time DESC
            LIMIT 10
            """,
            conn
        )

        if len(df) == 0:

            print("⚠️ market空")

            return

        # =========================
        # time変換
        # =========================
        if "time" in df.columns:
            df["time"] = pd.to_datetime(
                df["time"],
                errors="coerce"
            )

        # =========================
        # 時系列順
        # =========================
        df = df.sort_values("time")

        print("\n===== 最新データ =====")

        print(df.tail())

        # =========================
        # 数値列のみ
        # =========================
        numeric_df = df.select_dtypes(
            include=["number"]
        )

        # =========================
        # 統計
        # =========================
        print("\n===== 統計 =====")

        print(
            numeric_df.describe()
        )

        # =========================
        # 直近変化
        # =========================
        if len(df) >= 2:

            latest = df.iloc[-1]
            prev = df.iloc[-2]

            print("\n===== 直近変化 =====")

            # ===== close =====
            if "close" in df.columns:

                price_change = (
                    latest["close"]
                    - prev["close"]
                ) / (prev["close"] + 1e-6)

                print(
                    "価格変化:",
                    round(price_change, 6)
                )

            # ===== OI =====
            if "open_interest" in df.columns:

                oi_change = (
                    latest["open_interest"]
                    - prev["open_interest"]
                ) / (
                    prev["open_interest"]
                    + 1e-6
                )

                print(
                    "OI変化:",
                    round(oi_change, 6)
                )

            # ===== funding =====
            if "funding" in df.columns:

                print(
                    "funding:",
                    latest["funding"]
                )

            # ===== fear =====
            if "fear_greed" in df.columns:

                print(
                    "fear_greed:",
                    latest["fear_greed"]
                )

        # =========================
        # 異常値チェック
        # =========================
        print("\n===== 異常チェック =====")

        for col in numeric_df.columns:

            # ===== NaN =====
            if numeric_df[col].isna().any():

                print(f"⚠️ NaNあり: {col}")

            # ===== inf =====
            if (
                numeric_df[col]
                .isin([float("inf"), float("-inf")])
                .any()
            ):

                print(f"⚠️ infあり: {col}")

            # ===== 異常値 =====
            if (
                numeric_df[col]
                .abs()
                .max()
                > 1e6
            ):

                print(f"⚠️ 異常値: {col}")

        # =========================
        # 重複time
        # =========================
        if "time" in df.columns:

            dup = (
                df["time"]
                .duplicated()
                .sum()
            )

            print("\n重複time:", dup)
            print("\n===== MARKET SIGNAL =====")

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