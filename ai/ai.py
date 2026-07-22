#ai.py
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
import joblib
import os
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

TRAIN_DATA_PATH = os.path.abspath(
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
    "fake_breakout",
    "bull_trap",
    "bear_trap",
    "panic_sell",
    "liquidity_sweep",
    "short_squeeze",
    "trend_1h",
    "trend_4h",
    "ema50_diff_1h",
    "ema50_diff_4h",

]



model = None
scaler = None

# =========================
# モデル読み込み
# =========================
def load_model():

    global model, scaler

    try:

        if not os.path.exists(MODEL_PATH):
            print("⚠️ model.pklなし")
            return False

        if not os.path.exists(SCALER_PATH):
            print("⚠️ scaler.pklなし")
            return False

        model = joblib.load(MODEL_PATH)
        scaler = joblib.load(SCALER_PATH)

        print("✅ モデル読み込み完了")
        print("Model :", MODEL_PATH)
        print("Scaler:", SCALER_PATH)
        return True

    except Exception as e:

        print("❌ モデル読み込み失敗:", e)

        return False
    
def train_model():

    global model, scaler

    if not os.path.exists(TRAIN_DATA_PATH):
        print("❌ train_data.csvなし")
        return

   

    df = pd.read_csv(TRAIN_DATA_PATH)

    # =========================
    # ORDERBOOK DEBUG
    # =========================
    if "orderbook_imbalance" in df.columns:

        print("\n===== ORDERBOOK DEBUG =====")

        print(df["orderbook_imbalance"].describe())

        print(
            df["orderbook_imbalance"]
            .value_counts()
            .head(20)
        )

    else:

        print("❌ orderbook_imbalance列なし")

    if len(df) < 100:
        print("❌ データ不足")
        return



    # =========================
    # 時系列
    # =========================
    if "time" in df.columns:
        df = df.sort_values("time")

    # =========================
    # signal特徴量
    # =========================
    if "signal" in df.columns:

        df["signal_buy"] = (
            df["signal"] == "BUY"
        ).astype(int)

        df["signal_sell"] = (
            df["signal"] == "SELL"
        ).astype(int)

    else:


    # =========================
    # trend_accel補完
    # =========================
        df = pd.read_csv(TRAIN_DATA_PATH)
    # =========================
    # 使用特徴量
    # =========================
    use_cols = USE_COLS.copy()

    for col in use_cols:

        if col not in df.columns:
            df[col] = 0

    df[use_cols] = df[use_cols].fillna(0)

    # =========================
    # target
    # =========================
    if "target" not in df.columns:

        print("❌ target列なし")
        return

    df = df.dropna(subset=["target"])
    print("\n===== TRAIN DEBUG =====")

    print("件数:", len(df))

    print(
        df.isna()
        .sum()
        .sort_values(ascending=False)
        .head(20)
    )
    X = df[use_cols]

    y = df["target"]
    # =========================
    # scaler
    # =========================
    scaler = StandardScaler()

    X_scaled = scaler.fit_transform(X)

    # =========================
    # model
    # =========================
    model = RandomForestClassifier(
        n_estimators=600,
        max_depth=10,
        min_samples_leaf=3,
        class_weight="balanced",
        random_state=42,
        n_jobs=-1
    )

    model.fit(X_scaled, y)

    # =========================
    # 保存
    # =========================
    joblib.dump(model, MODEL_PATH)
    joblib.dump(scaler, SCALER_PATH)

    # =========================
    # Feature Importance
    # =========================
    importance = pd.DataFrame({
        "feature": use_cols,
        "importance": model.feature_importances_
    })

    importance = importance.sort_values(
        "importance",
        ascending=False
    )

    print("\n🔥 Feature Importance")
    if hasattr(model, "feature_names_in_"):
        print(model.feature_names_in_)
    else:
        print(use_cols)
    print(importance.head(20))
    FEATURE_PATH = os.path.abspath(
        os.path.join(
            os.path.dirname(__file__),
            "..",
            "feature_importance.csv"
        )
    )
    importance.to_csv(FEATURE_PATH, index=False)
    print("\n✅ AI学習完了")
    score = model.score(X_scaled, y)

    print()

    print("Training Accuracy:", round(score,4))    
# =========================
# 予測
# =========================
def predict(features):

    global model, scaler

    if model is None or scaler is None:

        print("⚠️ model未読込")

        return 0.5

    try:



        df = pd.DataFrame([features])

        for col in USE_COLS:

            if col not in df.columns:
                df[col] = 0

        df = df[USE_COLS].fillna(0)
      
        print(df.columns.tolist()) 
      
        X = scaler.transform(df)
        print("\n===== PREDICT DEBUG =====")

        print(features)
        prob = model.predict_proba(X)[0][1]

        # 安全化
        prob = max(min(prob, 0.999), 0.001)

        return float(prob)

    except Exception as e:

        print("❌ predict error:", e)

        return 0.5