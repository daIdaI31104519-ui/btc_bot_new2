import pandas as pd
import os

# =========================
# LOAD
# =========================

if not os.path.exists("train_data.csv"):
    print("❌ train_data.csvなし")
    exit()

df = pd.read_csv("train_data.csv")

print("件数:", len(df))

# =========================
# TIME
# =========================

df["time"] = pd.to_datetime(df["time"])

df["hour"] = df["time"].dt.hour
df["weekday"] = df["time"].dt.weekday

# =========================
# SIGNAL
# =========================

print("\n===== SIGNAL =====")

if "signal" in df.columns:

    signal_stats = (
        df.groupby("signal")["target"]
        .agg(["mean", "count"])
    )

    print(signal_stats)

# =========================
# EXIT
# =========================

print("\n===== EXIT =====")

if "exit_reason" in df.columns:

    exit_stats = (
        df.groupby("exit_reason")["pnl"]
        .agg(["mean", "count"])
    )

    print(exit_stats)

# =========================
# REGIME
# =========================

print("\n===== REGIME =====")

if "regime" in df.columns:

    regime_stats = (
        df.groupby("regime")["target"]
        .agg(["mean", "count"])
    )

    print(regime_stats)

# =========================
# WHALE
# =========================

print("\n===== WHALE =====")

if "whale_signal" in df.columns:

    whale_stats = (
        df.groupby("whale_signal")["target"]
        .agg(["mean", "count"])
    )

    print(whale_stats)

# =========================
# HOUR
# =========================

print("\n===== HOUR =====")

hour_stats = (
    df.groupby("hour")["target"]
    .agg(["mean", "count"])
)

hour_stats = hour_stats.sort_values(
    "mean",
    ascending=False
)

print(hour_stats)

# =========================
# WEEKDAY
# =========================

print("\n===== WEEKDAY =====")

day_stats = (
    df.groupby("weekday")["target"]
    .agg(["mean", "count"])
)

print(day_stats)

# =========================
# PROB ANALYSIS
# =========================

print("\n===== PROB =====")

for p in [0.50, 0.52, 0.55, 0.60]:

    buy = df[
        (df["signal"] == "BUY")
        &
        (df["prob"] > p)
    ]

    if len(buy) > 0:

        print(
            f"BUY > {p}",
            "件数:", len(buy),
            "勝率:", round(
                buy["target"].mean(),
                3
            )
        )

    sell = df[
        (df["signal"] == "SELL")
        &
        (df["prob"] < (1 - p))
    ]

    if len(sell) > 0:

        print(
            f"SELL < {1-p}",
            "件数:", len(sell),
            "勝率:", round(
                sell["target"].mean(),
                3
            )
        )

# =========================
# BEST HOURS
# =========================

good_hours = hour_stats[
    (hour_stats["mean"] > 0.52)
    &
    (hour_stats["count"] >= 10)
]

print("\n===== GOOD HOURS =====")

print(good_hours)

# =========================
# SUMMARY
# =========================

print("\n===== SUMMARY =====")

print(
    "勝率:",
    round(df["target"].mean(), 3)
)

print(
    "平均PnL:",
    round(df["pnl"].mean(), 6)
)

print(
    "最終残高:",
    round(df["balance"].iloc[-1], 2)
)