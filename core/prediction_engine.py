#prediction_engine.py
import sqlite3
import pandas as pd
import json
import time

from database.data import get_market
from indicators.feature_factory import create_features
from ai.ai import predict, load_model

import os
DB_PATH = "prediction.db"
DB_PATH = os.path.join(
    os.path.dirname(__file__),
    "prediction.db"
)
# =========================================
# 初期化
# =========================================
load_model()

prev_market = None

# =========================================
# prediction保存
# =========================================
def save_prediction(row):

    conn = sqlite3.connect(DB_PATH)

    df = pd.DataFrame([row])

    df.to_sql(
        "predictions",
        conn,
        if_exists="append",
        index=False
    )

    conn.close()

# =========================================
# prediction更新
# =========================================
def update_old_predictions(real_price):

    conn = sqlite3.connect(DB_PATH)

    try:

        df = pd.read_sql(
            """
            SELECT rowid, *
            FROM predictions
            WHERE checked = 0
            """,
            conn
        )

        if len(df) == 0:

            conn.close()

            return

        for _, row in df.iterrows():

            pred_price = row["pred_price"]

            error = abs(
                real_price - pred_price
            )

            direction_ok = 0

            # =========================================
            # 上下判定
            # =========================================
            if (
                (pred_price > row["current_price"]
                 and real_price > row["current_price"])
                or
                (pred_price < row["current_price"]
                 and real_price < row["current_price"])
            ):
                direction_ok = 1

            # =========================================
            # 更新
            # =========================================
            conn.execute(
                """
                UPDATE predictions

                SET
                    real_price=?,
                    error=?,
                    direction_ok=?,
                    checked=1

                WHERE rowid=?
                """,
                (
                    real_price,
                    error,
                    direction_ok,
                    row["rowid"]
                )
            )

        conn.commit()

    except Exception as e:

        print("❌ update error:", e)

    conn.close()

# =========================================
# メイン
# =========================================
while True:

    try:

        market = get_market()

        if market is None:

            time.sleep(5)

            continue

        # =========================================
        # 特徴量
        # =========================================
        features = create_features(
            market,
            prev_market
        )
        
        prev_market = market
         
        # =========================================
        # AI
        # =========================================
        prob = predict(features)

        confidence = abs(prob - 0.5)

        current_price = market["close"]

        # =========================================
        # 未来予測
        # =========================================
        move = confidence * 0.01

        if prob > 0.5:

            pred_price = current_price * (
                1 + move
            )

        else:

            pred_price = current_price * (
                1 - move
            )

        # =========================================
        # 保存
        # =========================================
        row = {

            "time": str(market["time"]),

            "current_price": current_price,

            "pred_price": pred_price,

            "prob": prob,

            "confidence": confidence,

            "real_price": 0,

            "error": 0,

            "direction_ok": 0,

            "checked": 0,
        }

        save_prediction(row)

        # =========================================
        # 過去prediction答え合わせ
        # =========================================
        update_old_predictions(
            current_price
        )

        # =========================================
        # prediction.json
        # =========================================
        with open("prediction.json", "w") as f:

            json.dump(
                {
                    "time": str(market["time"]),
                    "current_price": current_price,
                    "pred_price": pred_price,
                    "prob": prob,
                    "confidence": confidence,
                },
                f,
                indent=4
            )

        # =========================================
        # DEBUG
        # =========================================
        print(
            "\n🔮 prediction"
        )

        print(
            "current:",
            round(current_price, 2)
        )

        print(
            "predict:",
            round(pred_price, 2)
        )

        print(
            "prob:",
            round(prob, 3)
        )

        print(
            "conf:",
            round(confidence, 3)
        )

        time.sleep(300)

    except Exception as e:

        print("❌ prediction error:", e)

        time.sleep(10)