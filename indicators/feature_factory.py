#features.py # predict.py
from core.pattern_detector import detect_patterns

def create_features(market, prev_market=None):
    # =====================================
    # FEATURE INPUT DEBUG
    # =====================================
    print("\n===== FEATURE INPUT =====")
    print("Prev Market None :", prev_market is None)

    if prev_market is not None:
        print("Prev Time        :", prev_market.get("time"))
        print("Prev Close       :", prev_market.get("close"))
        print("Prev ATR         :", prev_market.get("atr"))
        print("Prev OI          :", prev_market.get("open_interest"))

    print("Current Time      :", market.get("time"))
    print("Current Close     :", market.get("close"))
    print("Current ATR       :", market.get("atr"))
    print("Current OI        :", market.get("open_interest"))
    import math

    # =========================
    # 安全取得
    # =========================
    close = max(float(market.get("close", 1)), 1e-6)

    ema50 = max(float(market.get("ema50", close)), 1e-6)
    ema200 = max(float(market.get("ema200", close)), 1e-6)

    atr = float(market.get("atr", 0))

    hour = int(market.get("hour", 0))
    weekday = int(market.get("weekday", 0))

    volume_raw = max(float(market.get("volume", 0)), 0)

    # =========================
    # 追加データ
    # =========================
    funding = float(market.get("funding", 0))

    fear_greed = float(
        market.get("fear_greed", 0)
    )

    orderbook_imbalance = float(
        market.get("orderbook_imbalance", 0)
    )

    open_interest = float(
        market.get("open_interest", 0)
    )

    # =========================
    # 基本特徴
    # =========================
    price_ema50_diff = (
        close - ema50
    ) / close

    atr_ratio = atr / close

    trend_strength = (
        ema50 - ema200
    ) / close

    ema_distance = (
        close - ema50
    ) / ema50

    trend_direction = (
        1 if ema50 > ema200 else -1
    )

    # =========================
    # 時間特徴
    # =========================
    hour_sin = math.sin(
        2 * math.pi * hour / 24
    )

    hour_cos = math.cos(
        2 * math.pi * hour / 24
    )

    weekday_sin = math.sin(
        2 * math.pi * weekday / 7
    )

    weekday_cos = math.cos(
        2 * math.pi * weekday / 7
    )

    # =========================
    # 初期値
    # =========================
    price_change = 0

    atr_change = 0

    volatility = 0

    fear_change = 0

    funding_change = 0

    oi_change = 0

    volatility_change = 0

    trend_accel = 0

    volume_change = 0

    # =========================
    # 前データ比較
    # =========================
    if prev_market is not None:

        prev_close = max(
            float(
                prev_market.get(
                    "close",
                    close
                )
            ),
            1e-6
        )

        prev_atr = float(
            prev_market.get(
                "atr",
                atr
            )
        )

        prev_volume = max(
            float(
                prev_market.get(
                    "volume",
                    0
                )
            ),
            0
        )
        # =====================================
        # VOLUME DEBUG
        # =====================================
        print("\n===== VOLUME DEBUG =====")
        print("Current Volume :", volume_raw)
        print("Prev Volume    :", prev_volume)

        if prev_volume == 0:
            print("⚠️ Prev Volume is ZERO")
        # ===== 基本変化 =====
        price_change = (
            (close - prev_close)
            / (prev_close + 1e-6)
        )

        atr_change = (
            (atr - prev_atr)
            / (prev_atr + 1e-6)
        )

        volatility = abs(price_change)

        # ===== ニュース変化 =====
        fear_change = (
            market.get("fear_greed", 0)
            - prev_market.get(
                "fear_greed",
                0
            )
        )

        funding_change = (
            market.get("funding", 0)
            - prev_market.get(
                "funding",
                0
            )
        )

        # ===== OI変化 =====
        prev_oi = prev_market.get(
            "open_interest",
            0
        )

        oi_change = (
            market.get(
                "open_interest",
                0
            )
            - prev_oi
        ) / (prev_oi + 1e-6)

        # ===== volatility変化 =====
        prev_volatility = abs(
            prev_market.get(
                "price_change",
                0
            )
        )

        volatility_change = (
            volatility
            - prev_volatility
        )

        # =====================================
        # TREND ACCEL
        # =====================================

        prev_trend_strength = prev_market.get("trend_strength")

        print("\n===== TREND ACCEL DEBUG =====")
        print("prev_trend_strength :", prev_trend_strength)
        print("current_trend_strength :", trend_strength)

        if prev_trend_strength is None:

            print("⚠️ prev_trend_strength is None")

            trend_accel = 0.0

        else:

            trend_accel = trend_strength - float(prev_trend_strength)

        print("trend_accel :", trend_accel)

        # ===== volume変化 =====
        raw_change = (
            (volume_raw - prev_volume)
            / (prev_volume + 1e-6)
        )

        volume_change = max(
            min(raw_change, 3),
            -3
        )

    # =========================
    # 正規化
    # =========================
    volume = math.log1p(volume_raw) / 10

    # =========================
    # features
    # =========================
    features = {

        "price_ema50_diff":
            price_ema50_diff,

        "atr_ratio":
            atr_ratio,

        "volatility":
            volatility,

        "trend_strength":
            trend_strength,

        "ema_distance":
            ema_distance,

        "hour_sin":
            hour_sin,

        "hour_cos":
            hour_cos,

        "weekday_sin":
            weekday_sin,

        "weekday_cos":
            weekday_cos,

        "funding":
            funding,

        "orderbook_imbalance":
            orderbook_imbalance,

        "fear_greed":
            fear_greed,

        "price_change":
            price_change,

        "atr_change":
            atr_change,

        "trend_direction":
            trend_direction,

        "open_interest":
            open_interest,

        "oi_change":
            oi_change,

        "fear_change":
            fear_change,

        "funding_change":
            funding_change,

        "volume_change":
            volume_change,

        "volatility_change":
            volatility_change,

        "trend_accel":
            trend_accel,
    }

    # =========================
    # pattern detector
    # =========================
    patterns = detect_patterns(
        market,
        features
    )

    features.update(patterns)
    # =====================================
    # DEBUG
    # =====================================
    print("\n===== FEATURE DEBUG =====")
    print(
        "trend:", features.get("trend_direction"),
        "strength:", features.get("trend_strength"),
        "funding:", features.get("funding"),
        "oi:", features.get("open_interest"),
        "orderbook:", features.get("orderbook_imbalance")
    )

    print(
        "fake_breakout:", features.get("fake_breakout"),
        "bull_trap:", features.get("bull_trap"),
        "bear_trap:", features.get("bear_trap"),
        "panic_sell:", features.get("panic_sell"),
        "liquidity_sweep:", features.get("liquidity_sweep"),
        "short_squeeze:", features.get("short_squeeze")
    )
    print("\n===== FEATURE COUNT =====")
    print("特徴量数:", len(features))
    print("特徴量一覧:", list(features.keys()))    
    # =====================================
    # 異常チェック
    # =====================================
    for key, value in features.items():

        if value is None:
            print(f"⚠️ {key} is None")

        if isinstance(value, float):

            if math.isnan(value):
                print(f"⚠️ {key} is NaN")

    # =====================================
    # FEATURE OUTPUT
    # =====================================
    print("\n===== FEATURE OUTPUT =====")

    zero_features = []

    for k, v in features.items():

        if isinstance(v, (int, float)):

            print(f"{k:<25}: {v}")

            if abs(v) < 1e-12:
                zero_features.append(k)

    print("\n===== ZERO FEATURES =====")

    if len(zero_features) == 0:

        print("None")

    else:

        for name in zero_features:
            print(" -", name)
    # =====================================
    # FEATURE SOURCE DEBUG
    # =====================================
    print("\n===== FEATURE SOURCE =====")

    print("Prev Market Exists :", prev_market is not None)

    if prev_market is not None:

        print("Prev Time          :", prev_market.get("time"))
        print("Prev Close         :", prev_market.get("close"))
        print("Prev ATR           :", prev_market.get("atr"))
        print("Prev OI            :", prev_market.get("open_interest"))

    print("Current Time       :", market.get("time"))
    print("Current Close      :", market.get("close"))
    print("Current ATR        :", market.get("atr"))
    print("Current OI         :", market.get("open_interest"))
    print("Calculated Volume Change :", volume_change)
    return features