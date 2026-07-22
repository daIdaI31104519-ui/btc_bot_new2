#bot.py
# =====================================
# Demo設定
# =====================================
POSITION_SIZE = 0.01

FEE = 0.0004

SLIPPAGE = 0.0002
import warnings
from database.market_memory import save_market_memory
warnings.filterwarnings(
    "ignore",
    message=".*sklearn.utils.parallel.delayed.*"
)
from monitor.ai_monitor import AIMonitor
from core.risk_manager import RiskManager
from core.regime_detector import detect_regime

from misc.trade_reason_analyzer import analyze_trade_reason
from core.ai_meeting import ai_meeting
import time
import json
import requests
from database.market_dna import save_market_dna
from database.data import get_market
from indicators.feature_factory import create_features
from ai.ai import predict, load_model
from misc.logger import save_trade
from core.signal_engine import generate_signal
from core.entry_engine import execute_entry
from core.exit_engine import execute_exit
from monitor.health_monitor import HealthMonitor
from collectors.whale_tracker import detect_whale
from core.market_analyzer import analyze_market
from research.expectation_engine import calculate_expectation
from core.market_dna import create_market_dna
from research.edge_registry import get_edge_score
from research.failure_museum import get_failure_score
from database.market_memory import get_memory_score
from research.pattern_discovery import discover_patterns
from research.dna_research import research_dna
from research.hypothesis_engine import generate_hypotheses
#from research.self_evolution import self_evolution
# =========================================
# ニュース取得
# =========================================
def safe_request(url):
    try:
        r = requests.get(url, timeout=15)

        if r.status_code != 200:
            return None

        return r.json()

    except:
        return None


def get_fear_greed():

    data = safe_request("https://api.alternative.me/fng/?limit=1")

    try:
        return int(data["data"][0]["value"]) / 100

    except:
        return 0.5


def get_funding():

    data = safe_request("https://fapi.binance.com/fapi/v1/premiumIndex?symbol=BTCUSDT")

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

        bids = sum(
            float(b[1])
            for b in data["bids"]
        )

        asks = sum(
            float(a[1])
            for a in data["asks"]
        )

        return (
            (bids - asks)
            /
            (bids + asks + 1e-6)
        )

    except:
        return 0

# =========================================
# 初期化
# =========================================
load_model()

import os

BASE_DIR = os.path.dirname(os.path.dirname(__file__))

STRATEGY_PATH = os.path.join(
    BASE_DIR,
    "strategy.json"
)

with open(STRATEGY_PATH, "r", encoding="utf-8") as f:
    strategy = json.load(f)

print("📦 strategy:", strategy)

# =========================================
# 状態
# =========================================
balance = 1000

monitor = AIMonitor()

risk = RiskManager()

health = HealthMonitor()

position = None
entry_price = 0
entry_time = 0

prev_market = None

# 重複足防止
last_market_time = None

# 連続ENTRY防止
last_entry_time = 0
MIN_ENTRY_INTERVAL = 30



# =========================================
# メイン
# =========================================
while True:

    try:

        market = get_market()

        if market is None:

            health.api_fail()

            if health.is_danger():

                print("🚨 TOO MANY API FAIL")

            time.sleep(5)

            continue

        else:

            health.api_ok()

        # =====================================
        # 同じ足は処理しない
        # =====================================
        if market["time"] == last_market_time:

            time.sleep(5)

            continue

        last_market_time = market["time"]


        
        # =========================================
        # ニュース
        # =========================================
        market["fear_greed"] = get_fear_greed()
        market["funding"] = get_funding()
        market["open_interest"] = get_open_interest()
        market["orderbook_imbalance"] = get_orderbook_imbalance()

        # =========================================
        # 特徴量
        # =========================================
        try:

            print(
                "BOT ORDERBOOK:",
                market.get("orderbook_imbalance")
            )

            print(
                "BOT OI:",
                market.get("open_interest")
            )

            # =========================
            # 特徴量
            # =========================
            features = create_features(
                market,
                prev_market
            )

            # =========================
            # Market DNA
            # =========================
            dna = create_market_dna(features)
            # =====================================
            # Research Score
            # =====================================

            features["edge_score"] = get_edge_score(dna)

            features["failure_score"] = get_failure_score(dna)

            features["memory_score"] = get_memory_score(dna)
            # =========================
            # Expectation Engine
            # =========================
        

            # Expectation
            expectation = calculate_expectation(dna)
            features["expectation"] = expectation




            print("\n===== EXPECTATION =====")
            print(expectation)
           

            # =========================
            # AI
            # =========================

        except Exception as e:

            print("❌ BOT ERROR:", e)

            health.add_error()

            if health.is_danger():

                print("🚨 SYSTEM DANGER")

            time.sleep(5)

            continue
        # =========================================
        # AI予測
        # =========================================
        try:

            # AI予測
            prob = predict(features)

            # 信頼度
            confidence = abs(prob - 0.5)
            confidence = min(confidence, 0.5)

            # 市場状態
            regime = detect_regime(features)

            features["regime"] = regime

            # クジラ検知
            whale = detect_whale(features)

            features["whale_signal"] = whale

            print("🐋 whale:", whale)
            print("📊 regime:", regime)

             # AI会議
            meeting = ai_meeting(
                ai_prob=prob,
                expectation=expectation,
                regime=regime,
                whale=whale,
                risk=risk,
                balance=balance
            )

            features["meeting"] = meeting
            print("\n===== AI MEETING =====")
            print(meeting)

            print(
                "MODEL INPUT",
                "trend:", features.get("trend_direction"),
                "strength:", round(
                    features.get("trend_strength", 0), 4
                ),
                "ema_diff:", round(
                    features.get("price_ema50_diff", 0), 4
                ),
                "atr_ratio:", round(
                    features.get("atr_ratio", 0), 6
                )
            )

        except Exception as e:

            print("❌ predict error:", e)

            time.sleep(5)

            continue
        # AI暴走防止
        if prob < 0 or prob > 1:
            prob = 0.5




        monitor.add_prob(prob)
        # =====================================
        # Expectation補正
        # =====================================

        if expectation["signal"] == "BUY":

            prob = min(prob + 0.05, 1.0)

        elif expectation["signal"] == "SELL":

            prob = max(prob - 0.05, 0.0)

        # =====================================
        # Signal
        # =====================================

        if meeting["signal"] == "BUY":

            prob = min(prob + 0.05,1.0)

        elif meeting["signal"] == "SELL": 

            prob = max(prob - 0.05,0.0)
        signal = generate_signal(

            strategy=strategy,

            prob=prob,

            features=features,

            regime=regime,

            whale=whale,

            expectation=expectation,

            monitor=monitor,

            risk=risk,

            balance=balance

        )
 
        # ExpectationがWAITなら最終的に見送り
        if meeting["signal"] == "WAIT":
            signal = None
        print(
            "FEATURE DEBUG",
            "trend:", features.get("trend_direction"),
            "strength:", round(
                features.get("trend_strength", 0), 4
            ),
            "ema_diff:", round(
                features.get("price_ema50_diff", 0), 4
            ),
            "atr_ratio:", round(
                features.get("atr_ratio", 0), 6
            )
        )

        print(
            "AI DEBUG",
            "prob:", round(prob, 3),
            "conf:", round(confidence, 3),
            "trend:",
            features.get("trend_direction"),
            "accel:",
            features.get("trend_accel"),
            "signal:",
            signal
        )

        position, new_entry_price, new_entry_time, last_entry_time = execute_entry(
            position=position,
            signal=signal,
            market=market,
            last_entry_time=last_entry_time,
            min_entry_interval=MIN_ENTRY_INTERVAL,
        )



        # =====================================
        # ENTRY成功
        # =====================================
        if new_entry_price is not None:

            entry_price = new_entry_price

            entry_time = new_entry_time

            prev_market = market.copy()

            time.sleep(10)

            continue

        # =========================================
        # EXIT
        # =========================================

        if position is not None:

            should_exit, pnl, exit_reason = execute_exit(
                position=position,
                entry_price=entry_price,
                entry_time=entry_time,
                market=market,
                features=features,
                confidence=confidence,
            )
            pnl -= (FEE * 2)
            pnl -= SLIPPAGE
            # =====================================
            # EXIT実行
            # =====================================

            if should_exit:

                balance *= 1 + pnl * POSITION_SIZE

                print(
                    "💰 EXIT",
                    position,
                    "PnL:",
                    round(pnl, 4),
                    "残高:",
                    round(balance, 2),
                    "reason:",
                    exit_reason,
                )

                # =================================
                # 勝因・敗因分析
                # =================================
                reason = analyze_trade_reason(features, pnl)

                print("🧠 reason:", reason)
                print("🧠 reason repr:", repr(reason))
                print("🧠 pnl:", pnl)
                print("🧠 trend:", features.get("trend_direction"))
                print("🧠 accel:", features.get("trend_accel"))
                                # 保存
                # =================================
                print(
                    "SAVE ORDERBOOK:",
                    features.get("orderbook_imbalance")
                )

                print(
                    "SAVE OI:",
                    features.get("open_interest")
                )

                save_trade(
                    market=market,
                    dna=dna,
                    features=features,
                    prob=prob,
                    signal=position,
                    pnl=pnl,
                    reason=reason,
                    exit_reason=exit_reason,
                    balance=balance,
                )
                save_market_memory(

                    market=market,

                    dna=dna,

                    features=features,

                    expectation=expectation,

                    ai_prob=prob,

                    signal=position,

                    pnl=pnl,

                    result="WIN" if pnl > 0 else "LOSS"

                )
                save_market_dna(
                    dna,
                    pnl,
                    position
                )
                # =====================================
                # Research
                # =====================================

                discover_patterns()

                research_dna()

                generate_hypotheses()

               # self_evolution()
                # risk更新
                # =================================
                risk.add_result(pnl)

                risk.check_dd(balance)
                position= None
                entry_price = 0
                entry_time = 0
                # =================================
                # position reset
                # =================================
                print(
                    "DEBUG",
                    "prob:", round(prob, 3),
                    "signal:", signal
                )
        # =========================================
        # DEBUG
        # =========================================
        print(
            "DEBUG",
            "time:",
            market["time"],
            "prob:",
            round(prob, 3),
            "conf:",
            round(confidence, 3),
            "signal:",
            signal,
            "balance:",
            round(balance, 2),
        )
        # =====================================
        # 次回特徴量計算用データ保存
        # =====================================
        prev_market = {
            **market,
            **features
        }

        print("\n===== PREV MARKET SAVE =====")
        print("Saved Keys :", len(prev_market))
        print("trend_strength :", prev_market.get("trend_strength"))
        print("price_change :", prev_market.get("price_change"))
        print("volatility :", prev_market.get("volatility"))
        print("trend_accel :", prev_market.get("trend_accel"))
        print("open_interest :", prev_market.get("open_interest"))
        print("funding :", prev_market.get("funding"))
        print("fear_greed :", prev_market.get("fear_greed"))

        time.sleep(10)

    except Exception as e:

        print("❌ BOT ERROR:", e)

        time.sleep(5)