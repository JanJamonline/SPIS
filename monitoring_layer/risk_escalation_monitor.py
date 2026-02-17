"""
SPIS Risk Escalation Monitor – Phase 12.1

Purpose:
- Detect abnormal risk escalation
- Detect instability
- Detect extreme conditions
- Advisory only (no execution)

Triggers:
- EXTREME trade risk
- UNSTABLE decision stability
- Flip count threshold
- Sudden risk score jump

Does NOT modify trading logic.
Monitoring layer only.
"""

from datetime import datetime, timezone


class RiskEscalationMonitor:

    def __init__(self, flip_threshold=3, risk_jump_threshold=25):
        self.flip_threshold = flip_threshold
        self.risk_jump_threshold = risk_jump_threshold
        self.previous_risk_score = None

    # ==========================================================
    # Public Method
    # ==========================================================

    def evaluate(self, trader_result):

        timestamp = datetime.now(timezone.utc).isoformat()

        risk_level = trader_result.get("trade_risk_level")
        risk_score = trader_result.get("trade_risk_score")
        stability = trader_result.get("stability")

        alerts = []

        # ------------------------------------------------------
        # EXTREME Risk Trigger
        # ------------------------------------------------------

        if risk_level == "EXTREME":
            alerts.append("EXTREME_RISK_LEVEL")

        # ------------------------------------------------------
        # Stability Trigger
        # ------------------------------------------------------

        if stability:
            if stability.get("stability_grade") == "UNSTABLE":
                alerts.append("DECISION_UNSTABLE")

            if stability.get("flip_count", 0) >= self.flip_threshold:
                alerts.append("EXCESSIVE_DECISION_FLIPS")

        # ------------------------------------------------------
        # Risk Jump Trigger
        # ------------------------------------------------------

        if self.previous_risk_score is not None:
            jump = abs(risk_score - self.previous_risk_score)
            if jump >= self.risk_jump_threshold:
                alerts.append("RISK_SCORE_SPIKE")

        self.previous_risk_score = risk_score

        # ------------------------------------------------------
        # Final Output
        # ------------------------------------------------------

        if alerts:
            return {
                "timestamp": timestamp,
                "escalation_triggered": True,
                "alerts": alerts
            }

        return {
            "timestamp": timestamp,
            "escalation_triggered": False,
            "alerts": []
        }
