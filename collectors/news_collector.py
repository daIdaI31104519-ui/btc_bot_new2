# news_collector.py

import sqlite3
import pandas as pd
import requests
from datetime import datetime, UTC

DB_PATH = "market.db"


# =========================================
# 安全API
# =========================================
def safe_get(url):

    try:

        r = requests.get(
            url,
            timeout=10
        )

        if r.status_code != 200:
            return None

        return r.json()

    except Exception as e:

        print("❌ API error:", e)

        return None


# =========================================
# Fear & Greed
# =========================================
def get_fear_greed():

    data = safe_get(
        "https://api.alternative.me/fng/?limit=1"
    )

    try:

        value = int(
            data["data"][0]["value"]
        )

        classification = data["data"][0][
            "value_classification"
        ]

        return {
            "fear_greed": value / 100,
            "classification": classification
        }

    except:

        return {
            "fear_greed": 0.5,
            "classification": "unknown"
        }


# =========================================
# Funding
# =========================================
def get_funding():

    data = safe_get(
        "https://fapi.binance.com/fapi/v1/premiumIndex?symbol=BTCUSDT"
    )

    try:

        return float(
            data["lastFundingRate"]
        )

    except:

        return 0


# =========================================
# Open Interest
# =========================================
def get_open_interest():

    data = safe_get(
        "https://fapi.binance.com/fapi/v1/openInterest?symbol=BTCUSDT"
    )

    try:

        return float(
            data["openInterest"]
        )

    except:

        return 0


# =========================================
# OrderBook Imbalance
# =========================================
def get_orderbook_imbalance():

    data = safe_get(
        "https://api.binance.com/api/v3/depth?symbol=BTCUSDT&limit=100"
    )

    try:

        bids = sum(
            float(x[1])
            for x in data["bids"]
        )

        asks = sum(
            float(x[1])
            for x in data["asks"]
        )

        imbalance = (
            bids - asks
        ) / (
            bids + asks + 1e-6
        )

        return float(
            round(imbalance, 6)
        )

    except Exception as e:

        print(
            "❌ orderbook error:",
            e
        )

        return 0


# =========================================
# 保存
# =========================================
def save_news(row):

    conn = sqlite3.connect(DB_PATH)

    df = pd.DataFrame([row])

    df.to_sql(
        "news_events",
        conn,
        if_exists="append",
        index=False
    )

    conn.close()


# =========================================
# 実行
# =========================================
def main():

    print("📰 news collector start")

    fg = get_fear_greed()

    funding = get_funding()

    oi = get_open_interest()

    orderbook = get_orderbook_imbalance()

    row = {

        "time": str(datetime.now(UTC)),

        "fear_greed": fg["fear_greed"],

        "classification": fg["classification"],

        "funding": funding,

        "open_interest": oi,

        "orderbook_imbalance": orderbook
    }

    save_news(row)

    print("\n✅ news saved")

    print(row)


if __name__ == "__main__":

    main()