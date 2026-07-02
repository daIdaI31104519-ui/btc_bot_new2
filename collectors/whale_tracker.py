# =========================================
# whale_tracker.py
# =========================================

def detect_whale(features):

    price_change = features.get(
        "price_change",
        0
    )

    oi_change = features.get(
        "oi_change",
        0
    )

    funding = features.get(
        "funding",
        0
    )

    orderbook = features.get(
        "orderbook_imbalance",
        0
    )

    trend = features.get(
        "trend_direction",
        0
    )

    # =====================================
    # DEBUG INPUT
    # =====================================
    print("\n===== WHALE INPUT =====")
    print("price_change :", round(price_change, 6))
    print("oi_change    :", round(oi_change, 6))
    print("funding      :", funding)
    print("orderbook    :", round(orderbook, 6))
    print("trend        :", trend)

    # =====================================
    # CONDITION DEBUG
    # =====================================
    print("\n===== WHALE CONDITION =====")
    print("Price > 0 :", price_change > 0)
    print("Price < 0 :", price_change < 0)
    print("OI > 0    :", oi_change > 0)
    print("OI < 0    :", oi_change < 0)

    # =====================================
    # Whale Detection
    # =====================================
    if price_change > 0 and oi_change > 0:
        signal = "new_longs"

    elif price_change > 0 and oi_change < 0:
        signal = "short_squeeze"

    elif price_change < 0 and oi_change > 0:
        signal = "new_shorts"

    elif price_change < 0 and oi_change < 0:
        signal = "long_liquidation"

    else:
        signal = "neutral"

    # =====================================
    # RESULT DEBUG
    # =====================================
    print("\n===== WHALE RESULT =====")
    print("signal :", signal)

    return signal