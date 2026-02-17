"""
SPIS Telemetry Engine – Phase 13

Purpose:
- Reads live_monitor_log.jsonl
- Computes rolling telemetry analytics
- Provides system health diagnostics
- Read-only (no core logic interference)
- Governance safe

Does NOT:
- Alter TraderEngine
- Trigger trades
- Modify intelligence outputs
"""

import json
import os
from statistics import mean, stdev


class TelemetryEngine:

    def __init__(self, log_file="live_monitor_log.jsonl", window_size=50):
        self.log_file = log_file
        self.window_size = window_size

    # ==========================================================
    # Load Logs
    # ==========================================================

    def _load_logs(self):

        if not os.path.exists(self.log_file):
            return []

        entries = []

        try:
            with open(self.log_file, "r", encoding="utf-8") as f:
                for line in f:
                    try:
                        entries.append(json.loads(line.strip()))
                    except Exception:
                        continue
        except Exception:
            return []

        return entries[-self.window_size:]

    # ==========================================================
    # Core Telemetry Computation
    # ==========================================================

    def compute(self):

        logs = self._load_logs()

        if not logs:
            return self._empty_response()

        risks = []
        biases = []
        escalations = []
        stability_scores = []

        for entry in logs:

            if "risk_score" in entry and entry["risk_score"] is not None:
                risks.append(entry["risk_score"])

            if "bias" in entry:
                biases.append(entry["bias"])

            if entry.get("escalation"):
                escalations.append(1)
            else:
                escalations.append(0)

            stability = entry.get("stability")
            if stability and isinstance(stability, dict):
                score = stability.get("instability_score")
                if score is not None:
                    stability_scores.append(score)

        # ------------------------------------------------------
        # Risk Metrics
        # ------------------------------------------------------

        rolling_risk_avg = mean(risks) if risks else 0
        risk_volatility = stdev(risks) if len(risks) > 1 else 0

        if risk_volatility < 10:
            risk_trend = "STABLE"
        elif risk_volatility < 20:
            risk_trend = "MODERATE_VARIATION"
        else:
            risk_trend = "UNSTABLE"

        # ------------------------------------------------------
        # Bias Flip Rate
        # ------------------------------------------------------

        flip_count = 0
        for i in range(1, len(biases)):
            if biases[i] != biases[i - 1]:
                flip_count += 1

        flip_rate = flip_count / max(1, len(biases))

        # ------------------------------------------------------
        # Escalation Rate
        # ------------------------------------------------------

        escalation_rate = sum(escalations) / max(1, len(escalations))

        # ------------------------------------------------------
        # Stability Trend
        # ------------------------------------------------------

        avg_instability = mean(stability_scores) if stability_scores else 0

        if avg_instability < 0.2:
            stability_trend = "IMPROVING"
        elif avg_instability < 0.5:
            stability_trend = "STABLE"
        else:
            stability_trend = "DEGRADING"

        # ------------------------------------------------------
        # System Health Score
        # ------------------------------------------------------

        health_score = 100

        health_score -= risk_volatility * 1.5
        health_score -= flip_rate * 50
        health_score -= escalation_rate * 60
        health_score -= avg_instability * 40

        health_score = max(0, min(100, health_score))

        if health_score >= 75:
            health_grade = "HEALTHY"
        elif health_score >= 50:
            health_grade = "WATCH"
        else:
            health_grade = "CRITICAL"

        return {
            "rolling_risk_avg": round(rolling_risk_avg, 2),
            "risk_trend": risk_trend,
            "flip_rate": round(flip_rate, 3),
            "escalation_rate": round(escalation_rate, 3),
            "stability_trend": stability_trend,
            "system_health_score": round(health_score, 2),
            "health_grade": health_grade
        }

    # ==========================================================
    # Empty Response
    # ==========================================================

    def _empty_response(self):

        return {
            "rolling_risk_avg": 0,
            "risk_trend": "NO_DATA",
            "flip_rate": 0,
            "escalation_rate": 0,
            "stability_trend": "NO_DATA",
            "system_health_score": 100,
            "health_grade": "UNKNOWN"
        }
