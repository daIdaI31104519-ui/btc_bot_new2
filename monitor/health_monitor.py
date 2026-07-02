class HealthMonitor:

    def __init__(self):

        self.error_count = 0

        self.api_fail_count = 0

        self.save_fail_count = 0

    # =====================================
    # API監視
    # =====================================
    def api_fail(self):

        self.api_fail_count += 1

        print(
            "⚠️ API FAIL:",
            self.api_fail_count
        )

    def api_ok(self):

        self.api_fail_count = 0

    # =====================================
    # ERROR監視
    # =====================================
    def add_error(self):

        self.error_count += 1

        print(
            "⚠️ ERROR COUNT:",
            self.error_count
        )

    def reset_error(self):

        self.error_count = 0

    # =====================================
    # SAVE監視
    # =====================================
    def save_fail(self):

        self.save_fail_count += 1

        print(
            "⚠️ SAVE FAIL:",
            self.save_fail_count
        )

    def save_ok(self):

        self.save_fail_count = 0

    # =====================================
    # 危険判定
    # =====================================
    def is_danger(self):

        if self.error_count >= 5:
            return True

        if self.api_fail_count >= 5:
            return True

        if self.save_fail_count >= 5:
            return True

        return False