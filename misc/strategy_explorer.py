#strategy_explorer.py
import sqlite3
import pandas as pd
import random
import json
import os
DB_PATH = os.path.join(
    os.path.dirname(__file__),
    "analysis.db"
)

# =========================================
# データ
# =========================================
conn = sqlite3.connect(DB_PATH)

df = pd.read_sql(
    "SELECT * FROM trades ORDER BY time ASC",
    conn
)

conn.close()

if len(df) < 200:

    print("❌ データ不足")

    exit()

# =========================================
# 時間
# =========================================
df["time"] = pd.to_datetime(df["time"])

df["hour"] = df["time"].dt.hour

# =========================================
# 結果
# =========================================
results = []

# =========================================
# ランダム探索
# =========================================
for i in range(300):

    # =========================
    # ランダム条件
    # =========================
    min_prob = random.uniform(0.50, 0.75)

    max_volatility = random.uniform(0.001, 0.02)

    min_confidence = random.uniform(0.03, 0.2)

    signal = random.choice([
        "BUY",
        "SELL"
    ])

    hour_start = random.randint(0, 20)

    hour_end = hour_start + random.randint(1, 4)

    # =========================
    # 条件
    # =========================
    cond = (
        (df["signal"] == signal)
        &
        (df["prob"] > min_prob)
        &
        (df["volatility"] < max_volatility)
    )

    # confidence
    if "confidence" in df.columns:

        cond &= (
            df["confidence"]
            > min_confidence
        )

    # 時間
    cond &= (
        df["hour"]
        >= hour_start
    )

    cond &= (
        df["hour"]
        <= hour_end
    )

    test = df[cond].copy()

    if len(test) < 20:
        continue

    # =========================
    # 勝率
    # =========================
    winrate = test["target"].mean()

    avg_pnl = test["pnl"].mean()

    score = (
        winrate * 100
        +
        avg_pnl * 1000
        +
        len(test) * 0.1
    )

    results.append({

        "signal": signal,

        "min_prob": round(min_prob, 3),

        "max_volatility": round(
            max_volatility,
            5
        ),

        "min_confidence": round(
            min_confidence,
            3
        ),

        "hour_start": hour_start,

        "hour_end": hour_end,

        "count": len(test),

        "winrate": round(winrate, 3),

        "avg_pnl": round(avg_pnl, 5),

        "score": round(score, 2),
    })

# =========================================
# 結果
# =========================================
result_df = pd.DataFrame(results)

if len(result_df) == 0:

    print("❌ 有効戦略なし")

    exit()

result_df.to_csv(
    "explorer_all_results.csv",
    index=False
)
result_df = result_df.sort_values(
    "score",
    ascending=False
)
best = result_df.iloc[0]

print("\n🏆 BEST STRATEGY")

print(best)

# =========================================
# 保存
# =========================================
best_strategy = {

    "signal": best["signal"],

    "prob": float(best["min_prob"]),

    "min_confidence": float(
        best["min_confidence"]
    ),

    "max_volatility": float(
        best["max_volatility"]
    ),

    "hours": list(
        range(
            int(best["hour_start"]),
            int(best["hour_end"]) + 1
        )
    ),

    "score": float(best["score"]),

    "trade_count": int(best["count"]),

    "winrate": float(best["winrate"]),

    "avg_pnl": float(best["avg_pnl"])
}

STRATEGY_PATH = os.path.abspath(
    os.path.join(
        os.path.dirname(__file__),
        "..",
        "explorer_strategy.json"
    )
)
with open(
    STRATEGY_PATH,
    "w",
    encoding="utf-8"
) as f:

    json.dump(
        best_strategy,
        f,
        indent=4
    )

print("\n✅ explorer_strategy.json 保存")
print()

print("="*60)

print("Strategy Explorer Complete")

print("="*60)

print(best_strategy)