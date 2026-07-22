#ai_performance_analyzer.py
import sqlite3
import pandas as pd
import json
import os
from database.config import PREDICTION_DB

DB_PATH = PREDICTION_DB
ANALYSIS_PATH = os.path.abspath(
    os.path.join(
        os.path.dirname(__file__),
        "..",
        "prediction_analysis.json"
    )
)
# =========================================
# 読み込み
# =========================================
def load_predictions():

    conn = sqlite3.connect(DB_PATH)

    df = pd.read_sql(
        """
        SELECT *
        FROM predictions
        WHERE checked = 1
        ORDER BY time ASC
        """,
        conn
    )

    conn.close()

    return df

# =========================================
# 分析
# =========================================
def analyze(df):

    if len(df) < 30:

        print("❌ prediction不足")

        return

    print("\n===== prediction analysis =====")

    # =========================================
    # 基本
    # =========================================
    accuracy = df["direction_ok"].mean()

    avg_error = df["error"].mean()

    print("件数:", len(df))

    print("方向正解率:", round(accuracy, 3))

    print("平均誤差:", round(avg_error, 2))
    if "time" in df.columns:

        df["time"] = pd.to_datetime(df["time"])

        df["weekday"] = df["time"].dt.day_name()

        print("\n===== WEEKDAY =====")

        print(

            df.groupby("weekday")["direction_ok"].mean()

        )
    if "time" in df.columns:

        df["time"]=pd.to_datetime(df["time"])

        df["hour"]=df["time"].dt.hour

        print()

        print("===== HOUR =====")

        print(
            df.groupby("hour")["direction_ok"].mean()
        )
    # =========================================
    # confidence分析
    # =========================================
    print("\n===== confidence =====")

    high_conf = df[
        df["confidence"] >= 0.10
    ]

    low_conf = df[
        df["confidence"] < 0.10
    ]
    if len(high_conf) > 0:

        print(
            "高confidence正解率:",
            round(
                high_conf["direction_ok"].mean(),
                3
            )
        )

    if len(low_conf) > 0:

        print(
            "低confidence正解率:",
            round(
                low_conf["direction_ok"].mean(),
                3
            )
        )
    print()

    print(df["error"].describe())
    # =========================================
    # 誤差ランキング
    # =========================================
    print("\n===== worst predictions =====")

    worst = df.sort_values(
        "error",
        ascending=False
    ).head(10)

    print(
        worst[
            [
                "time",
                "current_price",
                "pred_price",
                "real_price",
                "error",
                "confidence"
            ]
        ]
    )

    # =========================================
    # 保存
    # =========================================
    result = {

        "prediction_count": int(len(df)),

        "accuracy": float(accuracy),

        "avg_error": float(avg_error),

        "high_confidence_accuracy": float(
            high_conf["direction_ok"].mean()
        ) if len(high_conf)>0 else None,

        "low_confidence_accuracy": float(
            low_conf["direction_ok"].mean()
        ) if len(low_conf)>0 else None,

        "max_error": float(df["error"].max()),

        "min_error": float(df["error"].min())

    }

    with open(
        ANALYSIS_PATH,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            result,
            f,
            indent=4
        )

    print(
        "\n✅ prediction_analysis.json 保存"
    )
    print()

    print("="*70)

    print("Prediction Analyzer Complete")

    print("="*70)

    print("Rows :",len(df))

    print("Accuracy :",round(accuracy,3))
# =========================================
# 実行
# =========================================
def main():

    print("🔮 prediction analyzer start")

    df = load_predictions()

    analyze(df)

if __name__ == "__main__":

    main()
    