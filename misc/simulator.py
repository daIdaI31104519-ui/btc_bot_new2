import sqlite3
import pandas as pd

from ai.ai import predict, load_model
from misc.logger import save_trade
from indicators.features import create_features

# =========================
# 設定
# =========================
DB_PATH = "analysis.db"

MAX_HOLD = 12

FEE = 0.0004
SLIPPAGE = 0.0002

# =========================
# 初期化
# =========================
load_model()

conn = sqlite3.connect(DB_PATH)

df = pd.read_sql(
    "SELECT * FROM market ORDER BY time ASC",
    conn
)

conn.close()

# =========================
# 状態
# =========================
position = None

entry_price = 0
entry_index = 0

hold_count = 0

prev_row = None

trade_count = 0

# =========================
# メイン
# =========================
for i in range(len(df) - 5):

    row = df.iloc[i]

    future = df.iloc[i + 3]

    # =========================
    # 特徴量
    # =========================
    try:

        features = create_features(
            row.to_dict(),
            prev_row.to_dict()
            if prev_row is not None
            else None
        )

    except Exception as e:

        print("⚠️ features error:", e)

        continue

    prev_row = row

    # =========================
    # AI予測
    # =========================
    try:

        prob = predict(features)

    except Exception as e:

        print("⚠️ predict error:", e)

        continue

    confidence = abs(prob - 0.5)

    # =========================
    # feature取得
    # =========================
    volatility = features.get(
        "volatility",
        0
    )

    trend = features.get(
        "trend_direction",
        0
    )

    atr_ratio = features.get(
        "atr_ratio",
        0.001
    )

    trend_accel = features.get(
        "trend_accel",
        0
    )

    oi_change = features.get(
        "oi_change",
        0
    )

    # =========================
    # bias
    # =========================
    bias = (
        "BUY"
        if trend == 1
        else "SELL"
    )

    signal = None

    # =========================
    # SELL強化（重要）
    # =========================
    sell_boost = (
        trend == -1
        and trend_accel < 0
        and oi_change > 0
    )

    # =========================
    # ENTRY条件
    # =========================
    if confidence > 0.08:

        signal = (
            "BUY"
            if prob > 0.5
            else "SELL"
        )

    elif confidence > 0.05:

        signal = bias

    # 🔥 SELL強化
    if sell_boost and prob < 0.48:

        signal = "SELL"

    # =========================
    # volatilityフィルター
    # =========================
    if volatility > 0.03:

        signal = None

    # =========================
    # ENTRY
    # =========================
    if position is None and signal:

        position = signal

        entry_price = row["close"]

        entry_index = i

        hold_count = 0

        continue

    # =========================
    # EXIT
    # =========================
    if position is not None:

        hold_count += 1

        exit_price = future["close"]

        # ===== コスト込み =====
        if position == "BUY":

            pnl = (
                (
                    exit_price
                    * (1 - SLIPPAGE)
                    - entry_price
                    * (1 + SLIPPAGE)
                )
                / entry_price
            )

        else:

            pnl = (
                (
                    entry_price
                    * (1 - SLIPPAGE)
                    - exit_price
                    * (1 + SLIPPAGE)
                )
                / entry_price
            )

        pnl -= FEE

        # =========================
        # TP/SL
        # =========================
        dynamic_tp = (
            atr_ratio
            * (1.8 + confidence * 5)
        )

        dynamic_sl = (
            atr_ratio
            * (1.3 + (1 - confidence) * 2)
        )

        # =========================
        # EXIT条件
        # =========================
        exit_flag = False

        if pnl > dynamic_tp:
            exit_flag = True

        elif pnl < -dynamic_sl:
            exit_flag = True

        elif hold_count > max(
            MAX_HOLD,
            int(volatility * 100)
        ):
            exit_flag = True

        # =========================
        # 保存
        # =========================
        if exit_flag:

            save_trade(
                row,
                features,
                prob,
                position,
                pnl
            )

            trade_count += 1

            position = None

    # =========================
    # DEBUG
    # =========================
    if i % 200 == 0:

        print(
            f"DEBUG "
            f"i={i} "
            f"prob={round(prob,3)} "
            f"conf={round(confidence,3)} "
            f"vol={round(volatility,4)} "
            f"trades={trade_count}"
        )

print("✅ simulator 完了")
print("📊 trades:", trade_count)