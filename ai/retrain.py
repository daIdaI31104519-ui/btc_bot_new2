from ai.ai import train_model
import time
import os
import traceback

# =========================
# 再学習
# =========================
def retrain():

    print("🧠 再学習開始")

    start = time.time()

    # =========================
    # train_data確認
    # =========================
    if not os.path.exists("train_data.csv"):

        print("❌ train_data.csv が無い")

        return

    try:

        # =========================
        # 学習
        # =========================
        train_model()


        # =========================
        # model確認
        # =========================
        if not os.path.exists("model.pkl"):

            print("❌ model保存失敗")

            return

        if not os.path.exists("scaler.pkl"):

            print("❌ scaler保存失敗")

            return

        # =========================
        # 完了
        # =========================
        
        print(
            "✅ 再学習完了:",
            round(time.time() - start, 2),
            "秒"
        )

    except Exception as e:

        print("❌ 再学習失敗:", e)

        traceback.print_exc()

# =========================
# 実行
# =========================
if __name__ == "__main__":

    retrain()