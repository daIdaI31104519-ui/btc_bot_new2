import streamlit as st
import sqlite3
import pandas as pd
import json
import os

# =========================================
# DB
# =========================================
MARKET_DB = os.path.join(
    os.path.dirname(__file__),
    "market.db"
)

TRADES_DB = os.path.join(
    os.path.dirname(__file__),
    "trades.db"
)

PRED_DB = os.path.join(
    os.path.dirname(__file__),
    "prediction.db"
)

ANALYSIS_DB = os.path.join(
    os.path.dirname(__file__),
    "analysis.db"
)

# =========================================
# DB読み込み
# =========================================
def load_table(db_path, table):

    conn = sqlite3.connect(db_path)

    try:

        df = pd.read_sql(
            f"""
            SELECT *
            FROM {table}
            ORDER BY time DESC
            """,
            conn
        )

    except Exception as e:

        print("DB ERROR:", e)

        df = pd.DataFrame()

    conn.close()

    return df

# =========================================
# strategy
# =========================================
def load_strategy():

    try:

        with open("strategy.json") as f:

            return json.load(f)

    except:

        return {}

# =========================================
# prediction
# =========================================
def load_prediction():

    try:

        with open("prediction.json") as f:

            return json.load(f)

    except:

        return {}

# =========================================
# タイトル
# =========================================
st.title("🔥 BTC AI Dashboard")

# =========================================
# strategy
# =========================================
strategy = load_strategy()

st.subheader("📦 Current Strategy")

st.json(strategy)

# =========================================
# prediction
# =========================================
prediction = load_prediction()

st.subheader("🔮 Current Prediction")

st.json(prediction)

# =========================================
# trades
# =========================================
trades = load_table(
    TRADES_DB,
    "trades"
)

st.subheader("💰 Trades")

if len(trades) > 0:

    st.write("件数:", len(trades))

    # =========================
    # 勝率
    # =========================
    if "target" in trades.columns:

        winrate = trades["target"].mean()

        st.write(
            "勝率:",
            round(winrate, 3)
        )

    # =========================
    # balance
    # =========================
    if "balance" in trades.columns:

        st.line_chart(
            trades[::-1]["balance"]
        )

        # =========================
        # DD
        # =========================
        peak = trades["balance"].cummax()

        dd = (
            trades["balance"] - peak
        ) / peak

        st.write(
            "最大DD:",
            round(dd.min(), 3)
        )

    # =========================
    # 最新
    # =========================
    st.dataframe(
        trades.head(20)
    )
# =========================================
# 勝因分析
# =========================================
st.subheader("🧠 Trade Reasons")

if len(trades) > 0:

    if "reason" in trades.columns:

        st.write(
            trades[
                trades["reason"] != ""
            ]["reason"].value_counts()
        )
# =========================================
# Regime別勝率
# =========================================
st.subheader("📊 Regime Win Rate")

if len(trades) > 0:

    if "regime" in trades.columns:

        regime_stats = (
            trades.groupby("regime")["target"]
            .mean()
            .sort_values(ascending=False)
        )

        st.write(
            (regime_stats * 100).round(2)
        )

        # =========================================
        # Whale Signal別勝率
        # =========================================
        st.subheader("🐋 Whale Signal Win Rate")

        if len(trades) > 0:

            if "whale_signal" in trades.columns:

                whale_stats = (
                    trades.groupby("whale_signal")["target"]
                    .mean()
                    .sort_values(ascending=False)
                )

                st.write(
                    (whale_stats * 100).round(2)
                )
# =========================================
# EXIT分析
# =========================================
st.subheader("🚪 Exit Reasons")

if len(trades) > 0:

    if "exit_reason" in trades.columns:

        st.write(
            trades[
                trades["reason"] != ""
            ]["reason"].value_counts()
        )

else:

    st.warning("tradesなし")

# =========================================
# predictions
# =========================================
predictions = load_table(
    PRED_DB,
    "predictions"
)

st.subheader("🔮 Prediction Accuracy")

if len(predictions) > 0:

    if "checked" in predictions.columns:

        checked = predictions[
            predictions["checked"] == 1
        ]

        if len(checked) > 0:

            # =========================
            # 方向正解率
            # =========================
            if "direction_ok" in checked.columns:

                acc = checked[
                    "direction_ok"
                ].mean()

                st.write(
                    "方向正解率:",
                    round(acc, 3)
                )

            # =========================
            # 誤差
            # =========================
            if "error" in checked.columns:

                avg_error = checked[
                    "error"
                ].mean()

                st.write(
                    "平均誤差:",
                    round(avg_error, 2)
                )

                st.line_chart(
                    checked[::-1]["error"]
                )

    st.dataframe(
        predictions.head(20)
    )

else:

    st.warning("predictionなし")

# =========================================
# market
# =========================================
market = load_table(
    MARKET_DB,
    "market"
)

st.subheader("📈 Market")

if len(market) > 0:

    # =========================
    # BTC価格
    # =========================
    latest = market.iloc[0]

    if "close" in latest:

        st.metric(
            "BTC Price",
            round(latest["close"], 2)
        )

    # =========================
    # チャート
    # =========================
    st.line_chart(
        market[::-1]["close"]
    )

    # =========================
    # 最新データ
    # =========================
    st.dataframe(
        market.head(20)
    )

else:

    st.warning("marketなし")