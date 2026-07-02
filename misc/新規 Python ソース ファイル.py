import os
import shutil

BASE = r"C:\Users\user\OneDrive\Desktop\btc_bot_new2"

folders = {
    "collectors": [
        "collector.py",
        "market_collector.py",
        "news_collector.py",
        "funding_collector.py",
        "oi_collector.py",
        "fear_greed.py",
        "whale_tracker.py",
        "orderbook.py",
        "liquidation.py",
    ],

    "indicators": [
        "features.py",
        "feature_factory.py",
        "ema.py",
        "atr.py",
        "adx.py",
        "rsi.py",
        "macd.py",
    ],

    "core": [
        "analyzer.py",
        "market_analyzer.py",
        "signal_engine.py",
        "prediction_engine.py",
        "pattern_detector.py",
        "regime_detector.py",
        "entry_engine.py",
        "exit_engine.py",
        "risk_manager.py",
    ],

    "monitor": [
        "health_monitor.py",
        "ai_monitor.py",
    ],

    "ai": [
        "ai.py",
        "train.py",
        "retrain.py",
    ],

    "dashboard": [
        "streamlit_dashboard.py",
    ]
}

# フォルダ作成
for folder in folders:
    os.makedirs(os.path.join(BASE, folder), exist_ok=True)

# ファイル移動
for folder, files in folders.items():
    for file in files:
        src = os.path.join(BASE, file)
        dst = os.path.join(BASE, folder, file)

        if os.path.exists(src):
            shutil.move(src, dst)
            print(f"移動: {file} → {folder}")

print("整理完了")