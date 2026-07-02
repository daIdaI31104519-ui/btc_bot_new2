# =========================================
# risk_manager.py
# =========================================
import time
class RiskManager:

    def __init__(self):

        self.peak_balance = 1000

        self.dd_control = False

        self.recent_results = []

        self.stop_until = 0
    # =====================================
    # DD
    # =====================================
    def update_dd(self, balance):

        if balance > self.peak_balance:

            self.peak_balance = balance

        dd = (
            balance - self.peak_balance
        ) / self.peak_balance

        return dd

    # =====================================
    # DD停止
    # =====================================
    def check_dd(
        self,
        balance,
        dd_threshold=-0.2
    ):

        dd = self.update_dd(balance)

        if dd < dd_threshold:

            self.dd_control = True

        return self.dd_control

    # =====================================
    # DD回復
    # =====================================
    def recover_dd(
        self,
        balance,
        recovery_threshold=-0.05
    ):

        dd = self.update_dd(balance)

        if dd > recovery_threshold:

            self.dd_control = False

        return self.dd_control

    # =====================================
    # 連敗記録
    # =====================================
    def add_result(self, pnl):

        self.recent_results.append(pnl)

        if len(self.recent_results) > 10:

            self.recent_results.pop(0)

    # =====================================
    # 連敗数
    # =====================================
    def get_loss_streak(self):

        streak = 0

        for r in reversed(
            self.recent_results
        ):

            if r < 0:

                streak += 1

            else:

                break

        return streak

    # =====================================
    # ENTRY許可
    # =====================================
    def can_trade(
        self,
        balance,
        max_loss_streak=5
    ):

        print(
            "RISK DEBUG",
            "dd_control:", self.dd_control,
            "loss_streak:", self.get_loss_streak(),
            "peak_balance:", self.peak_balance,
            "balance:", balance
        )
        # =====================================
        # RISK DETAIL DEBUG
        # =====================================
        current_dd = self.update_dd(balance)
        loss_streak = self.get_loss_streak()

        print("\n===== RISK DETAIL =====")
        print("balance:", balance)
        print("peak_balance:", self.peak_balance)
        print("drawdown:", round(current_dd, 6))
        print("loss_streak:", loss_streak)
        print("dd_control:", self.dd_control)
        print("stop_until:", self.stop_until)
        # DD停止
        if self.dd_control:

            print("\n===== CAN TRADE RESULT =====")
            print("Trade Allowed : False")
            print("Reason : DD STOP")

            return False

        # 停止時間終了なら解除
        if (
            self.stop_until > 0
            and time.time() > self.stop_until
        ):

            print("✅ Risk stop released")

            self.stop_until = 0

            self.recent_results = []

        # 連敗停止
        if (
            self.get_loss_streak()
            >= max_loss_streak
        ):

            if self.stop_until == 0:

                self.stop_until = (
                    time.time() + 600
                )

                print(
                    "⚠️ LOSS STREAK STOP 1h"
                )
                print("\n===== LOSS STREAK DEBUG =====")
                print("balance:", balance)
                print("peak_balance:", self.peak_balance)
                print("drawdown:", round(current_dd, 6))
                print("loss_streak:", loss_streak)
                print("max_loss_streak:", max_loss_streak)
                print("dd_control:", self.dd_control)
                print("stop_until:", self.stop_until)

                print("\n===== CAN TRADE RESULT =====")
                print("Trade Allowed : False")
                print("Reason : LOSS STREAK")
            return False

        print("\n===== CAN TRADE RESULT =====")
        print("Trade Allowed : True")

        return True