#data.py
import requests
import pandas as pd
import sqlite3
import os
import time
DB_PATH = "market.db"
# =========================
# DB
# =========================
DB_PATH = os.path.join(
    os.path.dirname(__file__),
    "market.db"
)
conn = sqlite3.connect(DB_PATH)
# =========================
# 安全API
# =========================
BINANCE_URLS = [
    "https://api.binance.com",
    "https://api1.binance.com",
    "https://api2.binance.com",
    "https://api3.binance.com"
]

def safe_get(endpoint, retries=3):

    for _ in range(retries):

        for base in BINANCE_URLS:

            try:

                url = base + endpoint


                res = requests.get(
                    url,
                    timeout=15
                )
                if res.status_code == 200:
                    return res.json()

                print(
                    "API status:",
                    res.status_code,
                    base
                )

            except Exception as e:

                print(
                    "APIエラー:",
                    base,
                    type(e).__name__,
                    str(e)
                )

        time.sleep(1)

    return None

def get_higher_tf_trend(interval):

        data = safe_get(
            f"/api/v3/klines?symbol=BTCUSDT&interval={interval}&limit=200"
        )

        if not data:
            return {}

        df = pd.DataFrame(data)

        df.columns = [
            "time","open","high","low","close","volume",
            "_1","_2","_3","_4","_5","_6"
        ]

        df["close"] = pd.to_numeric(df["close"])

        ema50 = (
            df["close"]
            .ewm(span=50, adjust=False)
            .mean()
            .iloc[-1]
        )

        close = df["close"].iloc[-1]

        trend = 1 if close > ema50 else -1

        return {
            f"trend_{interval}": trend,
            f"ema50_diff_{interval}":
                (close - ema50) / ema50
        }

# =========================
# 市場データ取得
# =========================
def get_market():

    data = safe_get(
        "/api/v3/klines"
        "?symbol=BTCUSDT&interval=5m&limit=200"
    )

    if not data or not isinstance(data, list):
        return None

    df = pd.DataFrame(data)

    df.columns = [
        "time","open","high","low","close","volume",
        "_1","_2","_3","_4","_5","_6"
    ]

    # =========================
    # 型変換
    # =========================
    for col in [
        "open","high","low","close","volume"
    ]:
        df[col] = pd.to_numeric(
            df[col],
            errors="coerce"
        )

    df = df.dropna()

    if len(df) < 50:
        return None

    # =========================
    # 時間
    # =========================
    df["time"] = pd.to_datetime(
        df["time"],
        unit="ms"
    )

    # =========================
    # ATR
    # =========================
    df["prev_close"] = df["close"].shift(1)

    df["tr"] = df.apply(
        lambda x: max(
            x["high"] - x["low"],

            abs(x["high"] - x["prev_close"])
            if pd.notna(x["prev_close"])
            else 0,

            abs(x["low"] - x["prev_close"])
            if pd.notna(x["prev_close"])
            else 0,
        ),
        axis=1
    )

    atr = df["tr"].rolling(14).mean().iloc[-1]

    if pd.isna(atr):
        atr = 0

    # =========================
    # EMA
    # =========================
    ema50 = (
        df["close"]
        .ewm(span=50, adjust=False)
        .mean()
        .iloc[-1]
    )

    ema200 = (
        df["close"]
        .ewm(span=200, adjust=False)
        .mean()
        .iloc[-1]
    )

    # =========================
    # 最新行
    # =========================
    row = df.iloc[-1]

    higher_1h = get_higher_tf_trend("1h")
    higher_4h = get_higher_tf_trend("4h")

    return {

        "time": row["time"],

        "open": row["open"],
        "high": row["high"],
        "low": row["low"],
        "close": row["close"],

        "ema50": ema50,
        "ema200": ema200,

        "atr": atr,

        "hour": row["time"].hour,
        "weekday": row["time"].weekday(),

        "volume": row["volume"],

        **higher_1h,
        **higher_4h,
    }

# =========================
# DB初期化
# =========================
def init_db():

    conn = sqlite3.connect(DB_PATH)

    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS market (

        time TEXT UNIQUE,

        open REAL,
        high REAL,
        low REAL,
        close REAL,

        ema50 REAL,
        ema200 REAL,

        atr REAL,
        volume REAL,

        fear_greed REAL,
        funding REAL,
        open_interest REAL,
        orderbook_imbalance REAL,
        news_score REAL,

        price_ema50_diff REAL,
        atr_ratio REAL,
        volatility REAL,
        trend_strength REAL,
        ema_distance REAL,

        hour_sin REAL,
        hour_cos REAL,

        weekday_sin REAL,
        weekday_cos REAL,

        price_change REAL,
        atr_change REAL,

        trend_direction REAL,

        oi_change REAL,
        fear_change REAL,
        funding_change REAL,

        volume_change REAL,
        volatility_change REAL,

        trend_accel REAL,

        fake_breakout REAL,
        bull_trap REAL,
        bear_trap REAL,
        panic_sell REAL,
        liquidity_sweep REAL,
        short_squeeze REAL
    )
    """)

    conn.commit()
    conn.close()
# =========================
# DB保存
# =========================
def save_to_db(row):

    conn = sqlite3.connect(DB_PATH)

    try:

        df = pd.DataFrame([row])

        print("\n===== SAVE DEBUG =====")
        print(df.columns.tolist())

        cursor = conn.cursor()

        cursor.execute(
            "PRAGMA table_info(market)"
        )

        cols = cursor.fetchall()

        print("\n===== DB COLUMNS =====")

        for c in cols:
            print(c[1])

        df["time"] = (
            pd.to_datetime(df["time"])
            .astype(str)
        )

        print(df.dtypes)

        df.to_sql(
            "market",
            conn,
            if_exists="append",
            index=False
        )

        print("✅ DB保存成功")

    except Exception as e:

        print("\n===== SQL ERROR =====")

        print(type(e).__name__)

        print(repr(e))

        print(str(e))
# =========================
# 初期化
# =========================
init_db()