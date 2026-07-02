from ai.ai import train_model
import os
import pandas as pd

# =========================
# train_data確認
# =========================
if not os.path.exists("train_data.csv"):
    print("❌ train_data.csv が存在しない")
    exit()

try:
    df = pd.read_csv("train_data.csv")

except Exception as e:
    print("❌ CSV読み込み失敗:", e)
    exit()

# =========================
# データ数
# =========================
if len(df) < 100:
    print("❌ データ不足:", len(df))
    exit()

# =========================
# target確認
# =========================
if "target" not in df.columns:
    print("❌ target列なし")
    exit()

# =========================
# 勝率
# =========================
try:
    print("データ数:", len(df))
    print("勝率:", round(df["target"].mean(), 3))
except:
    pass

# =========================
# 学習
# =========================
try:

    print("🧠 学習開始")

    train_model()

    print("🔥 学習完了")

except Exception as e:

    print("❌ 学習失敗:", e)