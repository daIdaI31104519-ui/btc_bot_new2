# =========================================
# ai_monitor.py
# =========================================

import statistics


class AIMonitor:

    def __init__(self):

        self.last_probs = []

    # =====================================
    # prob記録
    # =====================================
    def add_prob(self, prob):

        self.last_probs.append(prob)

        if len(self.last_probs) > 50:
            self.last_probs.pop(0)

    # =====================================
    # DEBUG
    # =====================================
    def debug(self):

        if len(self.last_probs) == 0:
            return

        avg = sum(self.last_probs) / len(self.last_probs)

        std = statistics.pstdev(self.last_probs)

        print("\n===== AI MONITOR =====")
        print("Count        :", len(self.last_probs))
        print("Average Prob :", round(avg, 4))
        print("Max Prob     :", round(max(self.last_probs), 4))
        print("Min Prob     :", round(min(self.last_probs), 4))
        print("Std          :", round(std, 6))
        print("Last10       :", [round(x,3) for x in self.last_probs[-10:]])

    # =====================================
    # AI固定化検知
    # =====================================
    def is_stuck(self):

        if len(self.last_probs) < 20:
            return False

        avg = sum(self.last_probs) / len(self.last_probs)

        std = statistics.pstdev(self.last_probs)

        print("\n===== STUCK CHECK =====")
        print("Average :", round(avg,4))
        print("Std     :", round(std,6))

        if avg > 0.90:
            print("AI STUCK : BUY ONLY")
            return True

        if avg < 0.10:
            print("AI STUCK : SELL ONLY")
            return True

        if std < 0.01:
            print("AI STUCK : PROBABILITY NOT MOVING")
            return True

        return False

    # =====================================
    # confidence低下
    # =====================================
    def low_confidence(self):

        if len(self.last_probs) < 20:
            return False

        confs = [
            abs(p - 0.5)
            for p in self.last_probs
        ]

        avg_conf = sum(confs) / len(confs)

        print("\n===== CONFIDENCE CHECK =====")
        print("Average Confidence :", round(avg_conf,4))

        if avg_conf < 0.02:

            print("LOW CONFIDENCE")

            return True

        return False

    # =====================================
    # 急激な変化検知
    # =====================================
    def sudden_shift(self):

        if len(self.last_probs) < 10:
            return False

        old = sum(self.last_probs[-10:-5]) / 5
        new = sum(self.last_probs[-5:]) / 5

        diff = abs(new - old)

        print("\n===== SHIFT CHECK =====")
        print("Old Avg :", round(old,4))
        print("New Avg :", round(new,4))
        print("Diff    :", round(diff,4))

        if diff > 0.20:

            print("AI SHIFT DETECTED")

            return True

        return False