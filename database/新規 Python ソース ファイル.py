#config.py
# =========================================
# Database Config
# =========================================

import os

# databaseフォルダ
BASE_DIR = os.path.dirname(__file__)
PREDICTION_DB = os.path.join(
    BASE_DIR,
    "prediction.db"
)
# =========================================
# Database Paths
# =========================================

MARKET_DB = os.path.join(
    BASE_DIR,
    "market.db"
)

TRADES_DB = os.path.join(
    BASE_DIR,
    "trades.db"
)

MARKET_DNA_DB = os.path.join(
    BASE_DIR,
    "market_dna.db"
)

MARKET_MEMORY_DB = os.path.join(
    BASE_DIR,
    "market_memory.db"
)

PREDICTION_DB = os.path.join(
    BASE_DIR,
    "prediction.db"
)

# =========================================
# Debug
# =========================================

if __name__ == "__main__":

    print("===== DATABASE CONFIG =====")
    print("MARKET_DB       :", MARKET_DB)
    print("TRADES_DB       :", TRADES_DB)
    print("MARKET_DNA_DB   :", MARKET_DNA_DB)
    print("MARKET_MEMORY_DB:", MARKET_MEMORY_DB)
    print("PREDICTION_DB   :", PREDICTION_DB)