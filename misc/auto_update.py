import time
import subprocess

# =========================
# 設定
# =========================
INTERVAL = 3600  # 1時間

# =========================
# 実行関数
# =========================
def run(cmd):

    try:

        print(f"\n🚀 実行: {cmd}")

        result = subprocess.run(
            ["python", cmd],
            check=True,
            capture_output=True,
            text=True
        )

        print(result.stdout)

    except subprocess.CalledProcessError as e:

        print(f"❌ 実行失敗: {cmd}")

        print("===== stdout =====")
        print(e.stdout)

        print("===== stderr =====")
        print(e.stderr)

    except Exception as e:

        print("❌ エラー:", e)

# =========================
# メインループ
# =========================
while True:

    print("\n==============================")
    print("🔥 AUTO UPDATE START")
    print("==============================")

    # =========================
    # ① DB整理
    # =========================
    run("clean_db.py")

    # =========================
    # ② train_data.csv更新
    # export_csv.py が create_train_data役
    # =========================
    run("export_csv.py")

    # =========================
    # ③ AI再学習
    # =========================
    run("retrain.py")

    # =========================
    # ④ 戦略更新
    # =========================
    run("analyzer.py")

    # =========================
    # ⑤ バックテスト
    # =========================
    run("backtest.py")

    print("\n✅ AUTO UPDATE 完了")
    print(f"⏳ 次回まで {INTERVAL} 秒待機")

    time.sleep(INTERVAL)