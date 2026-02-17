"""
SPIS Phase 16 – Post Trade Analytics Engine

Analyzes execution log history.
No trade logic modification.
Pure analytical engine.
"""

import os
import json


class PostTradeAnalytics:

    def __init__(self, log_file="data/execution_log.json"):
        self.log_file = log_file

    def _load_logs(self):

        if not os.path.exists(self.log_file):
            return []

        try:
            with open(self.log_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return []

    # ==========================================================
    # Risk Distribution
    # ==========================================================

    def risk_distribution(self):

        logs = self._load_logs()

        distribution = {
            "LOW": 0,
            "MODERATE": 0,
            "HIGH": 0,
            "EXTREME": 0
        }

        for entry in logs:
            level = entry.get("trade_risk_level")
            if level in distribution:
                distribution[level] += 1

        return distribution

    # ==========================================================
    # Execution Throttle Stats
    # ==========================================================

    def throttle_statistics(self):

        logs = self._load_logs()

        total = len(logs)
        throttled = 0
        blocked = 0

        for entry in logs:
            control = entry.get("execution_control", {})

            if not control.get("execution_allowed", True):
                blocked += 1
            elif control.get("throttle_factor", 1.0) < 1.0:
                throttled += 1

        return {
            "total_decisions": total,
            "throttled": throttled,
            "blocked": blocked
        }

    # ==========================================================
    # Average Pressure
    # ==========================================================

    def average_pressure(self):

        logs = self._load_logs()

        if not logs:
            return 0

        total_pressure = sum(
            entry.get("pressure_index", 0)
            for entry in logs
        )

        return round(total_pressure / len(logs), 4)
