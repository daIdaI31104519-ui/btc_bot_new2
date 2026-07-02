# core/market_dna.py

def create_market_dna(features):

    dna = {

        "trend": round(features.get("trend_strength", 0) * 100000, 2),

        "fear": round(features.get("fear_greed", 0) * 100, 2),

        "funding": round(features.get("funding", 0) * 100000, 2),

        "oi": round(features.get("oi_change", 0) * 100, 2),

        "orderbook": round(
            features.get("orderbook_imbalance", 0) * 100,
            2
        ),

        "volatility": round(
            features.get("volatility", 0) * 100,
            2
        ),
    }

    return dna