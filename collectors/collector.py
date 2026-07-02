#collector.py
from database.data import get_market, save_to_db
from indicators.feature_factory import create_features

import pandas as pd
import time
import requests
import math
import traceback

# =========================
# 状態
# =========================
prev_market = None
last_time = None

# =========================
# API安全化
# =========================
def safe_request(url, retries=3):

    for _ in range(retries):

        try:

            r = requests.get(url, timeout=5)

            if r.status_code == 200:
                return r.json()

            print("API status:", r.status_code)

        except Exception as e:
            print("⚠️ APIエラー:", e)

        time.sleep(1)

    return None

# =========================
# ニュース取得
# =========================
def get_fear_greed():

    data = safe_request(
        "https://api.alternative.me/fng/?limit=1"
    )

    try:
        return int(data["data"][0]["value"]) / 100

    except:
        return 0.5

def get_funding():

    data = safe_request(
        "https://fapi.binance.com/fapi/v1/premiumIndex?symbol=BTCUSDT"
    )

    try:
        return float(data["lastFundingRate"])

    except:
        return 0

def get_open_interest():

    data = safe_request(
        "https://fapi.binance.com/fapi/v1/openInterest?symbol=BTCUSDT"
    )

    try:
        return float(data["openInterest"])

    except:
        return 0

def get_orderbook_imbalance():

    data = safe_request(
        "https://api.binance.com/api/v3/depth?symbol=BTCUSDT&limit=10"
    )

    try:

        bids = sum(float(b[1]) for b in data["bids"])

        asks = sum(float(a[1]) for a in data["asks"])

        return (
            (bids - asks)
            / (bids + asks + 1e-6)
        )

    except:
        return 0

def get_news_score():
    return 0

# =========================
# キャッシュ
# =========================
last_news_update = 0

cached_news = {
    "fear_greed": 0.5,
    "funding": 0,
    "open_interest": 0,
    "orderbook_imbalance": 0,
    "news_score": 0,
}

# =========================
# ニュースまとめ
# =========================
def get_news_data():

    global last_news_update
    global cached_news

    # 60秒更新
    if time.time() - last_news_update > 60:

        try:

            cached_news["fear_greed"] = get_fear_greed()

            cached_news["funding"] = get_funding()

            cached_news["open_interest"] = get_open_interest()

            cached_news["orderbook_imbalance"] = (
                get_orderbook_imbalance()
            )

            cached_news["news_score"] = get_news_score()

            last_news_update = time.time()

            print("📰 news更新")

        except Exception as e:

            print("⚠️ news取得失敗:", e)

    return cached_news.copy()

# =========================
# 異常値制御
# =========================
def clip_value(v, min_v, max_v):

    return max(min(v, max_v), min_v)

# =========================
# データ検証
# =========================
def validate_data(row):

    for k, v in row.items():

        if v is None:

            print(f"❌ None: {k}")

            return False

        if isinstance(v, (float, int)):

            if pd.isna(v):

                print(f"❌ NaN: {k}")

                return False

            if math.isinf(v):

                print(f"❌ inf: {k}")

                return False

            # 🔥 OIは除外
            if k != "open_interest":

                if abs(v) > 1e6:

                    print(f"❌ 異常値: {k}={v}")

                    return False

    return True

# =========================
# 次の5分足待機
# =========================
def wait_next_candle():

    now = time.time()

    remain = 300 - (int(now) % 300)

    # 少し余裕
    sleep_sec = remain + 2

    print(f"⏳ 次足待機: {sleep_sec}秒")

    time.sleep(sleep_sec)

# =========================
# collector
# =========================
def run_collector():

    global prev_market
    global last_time

    print("🚀 collector start")

    while True:

        try:

            market = get_market()

            if market is None:

                print("⚠️ market取得失敗")

                time.sleep(5)

                continue

            # 重複防止
            if last_time == market["time"]:

                wait_next_candle()

                continue

            last_time = market["time"]

            # =========================
            # ニュース
            # =========================
            news = get_news_data()
            # =====================================
            # COLLECTOR API DEBUG
            # =====================================
            print("\n===== COLLECTOR API =====")
            print("Time            :", market.get("time"))
            print("Open            :", market.get("open"))
            print("High            :", market.get("high"))
            print("Low             :", market.get("low"))
            print("Close           :", market.get("close"))
            print("Volume          :", market.get("volume"))
            print("EMA50           :", market.get("ema50"))
            print("EMA200          :", market.get("ema200"))
            print("ATR             :", market.get("atr"))
            print("Funding         :", news.get("funding"))
            print("OpenInterest    :", news.get("open_interest"))
            print("FearGreed       :", news.get("fear_greed"))
            print("OrderBook       :", news.get("orderbook_imbalance"))
            print("NewsScore       :", news.get("news_score"))
            # =========================
            # 異常値補正
            # =========================
            news["funding"] = clip_value(
                news["funding"],
                -0.05,
                0.05
            )

            news["fear_greed"] = clip_value(
                news["fear_greed"],
                0,
                1
            )

            news["orderbook_imbalance"] = clip_value(
                news["orderbook_imbalance"],
                -1,
                1
            )
            # =====================================
            # DATA CHECK
            # =====================================
            print("\n===== DATA CHECK =====")

            checks = {
                "close>0": market.get("close", 0) > 0,
                "ema50>0": market.get("ema50", 0) > 0,
                "ema200>0": market.get("ema200", 0) > 0,
                "atr>0": market.get("atr", 0) > 0,
                "volume>0": market.get("volume", 0) > 0,
                "OI>0": news.get("open_interest", 0) > 0,
                "Funding": -0.05 <= news.get("funding", 0) <= 0.05,
                "Fear": 0 <= news.get("fear_greed", 0) <= 1,
                "OrderBook": -1 <= news.get("orderbook_imbalance", 0) <= 1,
            }

            for k, v in checks.items():
                print(f"{k:<15}: {'OK' if v else 'NG'}")
            # =========================
            # 特徴量
            # =========================
            features = create_features(
                {**market, **news},
                prev_market
            )
            # =====================================
            # FEATURE SUMMARY
            # =====================================
            print("\n===== FEATURE SUMMARY =====")

            print("Feature Count :", len(features))

            for k, v in features.items():

                if isinstance(v, float):

                    print(f"{k:<25}: {round(v,6)}")

                else:

                    print(f"{k:<25}: {v}")
            # =========================
            # 保存データ
            # =========================
            row = {

                # ===== market =====
                "time": str(market["time"]),

                "open": market.get("open", 0),
                "high": market.get("high", 0),
                "low": market.get("low", 0),

                "close": market.get("close", 0),

                "ema50": market.get("ema50", 0),
                "ema200": market.get("ema200", 0),

                "atr": market.get("atr", 0),

                "volume": market.get("volume", 0),

                # ===== news =====
                **news,

                # ===== features =====
                **features,
            }

            # =========================
            # 検証
            # =========================
            if not validate_data(row):

                print("⚠️ データスキップ")

                wait_next_candle()

                continue

            # =========================
            # 保存
            # =========================
            save_to_db(row)

            print(
                "DEBUG ORDERBOOK:",
                row.get("orderbook_imbalance")
            )
            # =====================================
            # SAVE DEBUG
            # =====================================
            print("\n===== SAVE DEBUG =====")

            print("Columns :", len(row))

            print("Keys :")

            for k in sorted(row.keys()):

                print(" -", k)

            print("Save Success")
            # =========================
            # prev更新
            # =========================
            prev_market = {
                **market,
                **news,
                **features,
            }.copy()

            # =====================================
            # PREV MARKET DEBUG
            # =====================================
            print("\n===== PREV MARKET =====")

            print("close :", prev_market.get("close"))
            print("ema50 :", prev_market.get("ema50"))
            print("ema200 :", prev_market.get("ema200"))
            print("funding :", prev_market.get("funding"))
            print("oi :", prev_market.get("open_interest"))
            print(
                "✅ collector saved:",
                market["time"],
                "close:",
                round(market["close"], 2)
            )
            print("\n===== COLLECTOR END =====")
            print("Next Candle Waiting...")
            print("=" * 40)
            # 次足待機
            wait_next_candle()

        except Exception as e:

            print("❌ collector error:", e)

            traceback.print_exc()

            time.sleep(10)

# =========================
# 実行
# =========================
if __name__ == "__main__":

    run_collector()