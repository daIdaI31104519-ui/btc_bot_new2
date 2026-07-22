#trainer_from_logs.py
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
import joblib
import os
CSV_PATH = os.path.abspath(
    os.path.join(
        os.path.dirname(__file__),
        "..",
        "train_data.csv"
    )
)
# =========================
# 特徴量
# =========================
USE_COLS = [

    "price_ema50_diff",
    "atr_ratio",
    "volatility",
    "trend_strength",

    "ema_distance",

    "hour_sin",
    "hour_cos",

    "weekday_sin",
    "weekday_cos",

    "funding",
    "orderbook_imbalance",
    "fear_greed",

    "price_change",
    "atr_change",

    "trend_direction",
    "trend_1h",
    "trend_4h",
    "ema50_diff_1h",
    "ema50_diff_4h",

    # =====================================
    # 強化特徴量
    # =====================================

    "open_interest",
    "oi_change",

    "fear_change",
    "funding_change",

    "volume_change",

    "volatility_change",

    "trend_accel",
]

# =========================
# データ読み込み
# =========================
def load_data():

    if not os.path.exists(CSV_PATH):

        raise FileNotFoundError(
            f"CSVが見つかりません: {CSV_PATH}"
        )

    try:

        df = pd.read_csv(CSV_PATH)

    except Exception as e:

        print("❌ CSV読み込み失敗:", e)

        raise

    # ===== 時系列 =====
    if "time" in df.columns:
        df = df.sort_values("time")

    # ===== 必須 =====
    required = ["target"]

    for col in required:
        if col not in df.columns:
            print(f"❌ 必須列なし: {col}")
            exit()

    return df

# =========================
# 前処理
# =========================
def preprocess(df):

    # ===== 列不足補完 =====
    for col in USE_COLS:

        if col not in df.columns:
            print(f"⚠️ 列不足 → 0補完: {col}")
            df[col] = 0

        df[col] = pd.to_numeric(
            df[col],
            errors="coerce"
        )

    # ===== target =====
    df["target"] = pd.to_numeric(
        df["target"],
        errors="coerce"
    )

    # ===== NaN除去 =====
    df = df.dropna(subset=USE_COLS + ["target"])

    # ===== 外れ値 =====
    if "volatility" in df.columns:

        q99 = df["volatility"].quantile(0.99)

        df = df[
            df["volatility"] < q99
        ]

    # ===== データ数 =====
    print("データ数:", len(df))

    if len(df) > 0:
        print(
            "勝率:",
            round(df["target"].mean(), 3)
        )

    return df

# =========================
# 学習
# =========================

def train(df):

    X = df[USE_COLS]
    y = df["target"]

    scaler = StandardScaler()

    X_scaled = scaler.fit_transform(X)

    model = RandomForestClassifier(
        n_estimators=300,
        max_depth=6,
        min_samples_leaf=5,
        class_weight="balanced",
        random_state=42,
        n_jobs=-1
    )

    model.fit(X_scaled, y)
    score = model.score(

        X_scaled,

        y

    )
    print()

    print("="*70)

    print("TRAIN RESULT")

    print("="*70)

    print("Accuracy :", round(score,4))
    print()

    print("Training Accuracy:", round(score,4))
    # ===== 保存 =====
    MODEL_PATH = os.path.abspath(
        os.path.join(
            os.path.dirname(__file__),
            "..",
            "model.pkl"
        )
    )

    SCALER_PATH = os.path.abspath(
        os.path.join(
            os.path.dirname(__file__),
            "..",
            "scaler.pkl"
        )
    )
    joblib.dump(model, MODEL_PATH)
    joblib.dump(scaler, SCALER_PATH)
    importance = pd.DataFrame({

        "feature": USE_COLS,

        "importance": model.feature_importances_

    })

    importance = importance.sort_values(

        "importance",

        ascending=False

    )

    print()

    print("===== FEATURE IMPORTANCE =====")

    print(importance)
    print()

    print(importance.head(20))
    print()

    print("="*70)

    print("MODEL SAVED")

    print("="*70)

    print("model :",MODEL_PATH)

    print("scaler:",SCALER_PATH)

    print("🔥 学習完了")
    print()

    print("学習件数 :", len(df))

    print("特徴量数 :", len(USE_COLS))
# =========================
# 実行
# =========================
def main():

    df = load_data()

    print()

    print("=" * 70)
    print("TRAIN START")
    print("=" * 70)

    print("Rows :", len(df))
    print("Cols :", len(df.columns))

    if len(df) < 50:

        print("❌ データ不足")

        return

    df = preprocess(df)

    if len(df) < 50:

        print("❌ 前処理後データ不足")

        return

    train(df)

if __name__ == "__main__":
    main()