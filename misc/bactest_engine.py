#bactest_engine.py
import time
import json
import requests

from database.market_dna import save_market_dna
from collections import deque
from core.market_dna import create_market_dna
from database.data import get_market
from indicators.feature_factory import create_features
from ai.ai import predict, load_model
from misc.logger import save_trade

# =========================
# 設定
# =========================
TRADE_SIZE = 0.01

MAX_HOLD = 3

FEE = 0.0004
SLIPPAGE = 0.0002

# =========================
# API
# =========================
def safe_request(url):

    try:

        r = requests.get(url, timeout=5)

        if r.status_code != 200:
            return None

        return r.json()

    except:
        return None

# =========================
# fear greed
# =========================
def get_fear_greed():

    data = safe_request(
        "https://api.alternative.me/fng/?limit=1"
    )

    try:
        return int(data["data"][0]["value"]) / 100

    except:
        return 0.5

# =========================
# funding
# =========================
def get_funding():

    data = safe_request(
        "https://fapi.binance.com/fapi/v1/premiumIndex?symbol=BTCUSDT"
    )

    try:
        return float(data["lastFundingRate"])

    except:
        return 0

# =========================
# 次足待機
# =========================
def wait_next_candle():

    now = time.time()

    remain = 300 - (int(now) % 300)

    sleep_sec = remain + 2

    print("⏳ wait:", sleep_sec)

    time.sleep(sleep_sec)

# =========================
# 初期化
# =========================
load_model()

with open("strategy.json") as f:

    strategy = json.load(f)

print("📦 strategy:", strategy)

# =========================
# 状態
# =========================
balance = 1000

peak = 1000

position = None

entry_price = 0

entry_time = None

hold_count = 0

prev_market = None

# =========================
# DD
# =========================
dd_control = False

# =========================
# 連敗
# =========================
recent_results = deque(maxlen=10)

# =========================
# メイン
# =========================
while True:

    try:

        market = get_market()

        if market is None:

            print("⚠️ market失敗")

            time.sleep(5)

            continue

        # =========================
        # ニュース
        # =========================
        market["fear_greed"] = get_fear_greed()

        market["funding"] = get_funding()

        # =========================
        # 特徴量
        # =========================
        features = create_features(
            market,
            prev_market
        )
        dna = create_market_dna(features)

        print("\n===== MARKET DNA =====")
        print(dna)
        # =========================
        # AI
        # =========================
        prob = predict(features)

        confidence = abs(prob - 0.5)

        hour = market["time"].hour

        # =========================
        # signal
        # =========================
        signal = None

        if prob > strategy["prob"]:

            signal = "BUY"

        elif prob < (1 - strategy["prob"]):

            signal = "SELL"

        # =========================
        # confidence
        # =========================
        if confidence < strategy.get("min_confidence", 0.05):

            signal = None

        # =========================
        # 時間分離
        # =========================
        if signal == "BUY":

            if (
                strategy.get("buy_hours")
                and hour not in strategy["buy_hours"]
            ):
                signal = None

        elif signal == "SELL":

            if (
                strategy.get("sell_hours")
                and hour not in strategy["sell_hours"]
            ):
                signal = None

        # =========================
        # volatility
        # =========================
        if (
            features.get("volatility", 0)
            >
            strategy["max_volatility"]
        ):

            signal = None

        # =========================
        # 連敗
        # =========================
        loss_streak = 0

        for r in reversed(recent_results):

            if r < 0:
                loss_streak += 1
            else:
                break

        if loss_streak >= strategy["max_loss_streak"]:

            signal = None

            print("⚠️ 連敗停止")

        # =========================
        # ENTRY
        # =========================
        if (
            position is None
            and signal
            and not dd_control
        ):

            position = signal

            entry_price = market["close"]

            entry_time = market["time"]

            hold_count = 0

            print(
                "🚀 ENTRY",
                signal,
                round(entry_price, 2)
            )

            entry_dna = dna.copy()

            prev_market = market

            wait_next_candle()

            continue

        # =========================
        # EXIT
        # =========================
        if position is not None:

            hold_count += 1

            exit_price = market["close"]

            # ===== pnl =====
            if position == "BUY":

                pnl = (
                    (
                        exit_price
                        * (1 - SLIPPAGE)
                        -
                        entry_price
                        * (1 + SLIPPAGE)
                    )
                    / entry_price
                )

            else:

                pnl = (
                    (
                        entry_price
                        * (1 - SLIPPAGE)
                        -
                        exit_price
                        * (1 + SLIPPAGE)
                    )
                    / entry_price
                )

            pnl -= FEE

            # =========================
            # TP/SL
            # =========================
            atr_ratio = features.get(
                "atr_ratio",
                0.001
            )

            dynamic_tp = (
                atr_ratio
                * (1.8 + confidence * 4)
            )

            dynamic_sl = (
                atr_ratio
                * (1.2 + (1 - confidence) * 2)
            )

            exit_flag = False

            if pnl > dynamic_tp:
                exit_flag = True

            elif pnl < -dynamic_sl:
                exit_flag = True

            elif hold_count >= MAX_HOLD:
                exit_flag = True

            # =========================
            # EXIT実行
            # =========================
            if exit_flag:

                balance *= (
                    1 + pnl * TRADE_SIZE
                )

                print(
                    "💰 EXIT",
                    position,
                    round(pnl, 4),
                    "balance:",
                    round(balance, 2)
                )

                # 保存


                save_trade(
                    market,
                    features,
                    entry_dna,
                    prob,
                    position,
                    pnl
                )
                save_market_dna(
                    entry_dna,
                    pnl,
                    position
                )
                recent_results.append(pnl)

                # ===== DD =====
                peak = max(
                    peak,
                    balance
                )

                dd = (
                    (balance - peak)
                    / peak
                )

                if dd < strategy["dd_threshold"]:

                    dd_control = True

                    print("⚠️ DD停止")

                if (
                    dd_control
                    and
                    dd > strategy["recovery_threshold"]
                ):

                    dd_control = False

                    print("✅ DD回復")

                position = None

        # =========================
        # DEBUG
        # =========================
        print(
            "DEBUG",
            "prob:", round(prob, 3),
            "conf:", round(confidence, 3),
            "signal:", signal,
            "balance:", round(balance, 2)
        )

        prev_market = market

        wait_next_candle()

    except Exception as e:

        print("❌ bot error:", e)

        time.sleep(10)
        