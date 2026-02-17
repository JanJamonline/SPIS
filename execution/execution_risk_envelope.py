"""
SPIS Phase 15 — Execution Risk Envelope
Soft Throttle + Hard Kill Switch

Purpose:
Controls whether execution is:
- Allowed normally
- Throttled (reduced exposure)
- Completely blocked (kill switch)

Advisory layer.
Does NOT override logic.
Does NOT modify signals.
Only classifies execution condition.
"""

from governance.audit_log import log_event


class ExecutionRiskEnvelope:

    def __init__(
        self,
        trade_risk_level,
        trade_risk_score,
        stability_result,
        macro_state,
        pressure_index,
        dominant_scenario
    ):

        self.trade_risk_level = trade_risk_level
        self.trade_risk_score = trade_risk_score
        self.stability_result = stability_result
        self.macro_state = macro_state
        self.pressure_index = pressure_index
        self.dominant_scenario = dominant_scenario

    # ==========================================================
    # Evaluate Execution Condition
    # ==========================================================

    def evaluate(self):

        throttle_factor = 1.0
        execution_allowed = True
        reason = "NORMAL"

        # --------------------------------------
        # HARD KILL CONDITIONS
        # --------------------------------------

        if self.macro_state == "CRISIS":
            execution_allowed = False
            reason = "MACRO_CRISIS"
            throttle_factor = 0.0

        elif self.trade_risk_level == "EXTREME":
            execution_allowed = False
            reason = "EXTREME_RISK"
            throttle_factor = 0.0

        # --------------------------------------
        # SOFT THROTTLE CONDITIONS
        # --------------------------------------

        elif self.trade_risk_level == "HIGH":
            throttle_factor = 0.5
            reason = "HIGH_RISK_THROTTLE"

        elif self.pressure_index > 0.75:
            throttle_factor = 0.6
            reason = "HIGH_PRESSURE_THROTTLE"

        elif self.dominant_scenario == "SIDEWAYS":
            throttle_factor = 0.7
            reason = "LOW_EXPANSION_THROTTLE"

        # --------------------------------------
        # Stability Adjustment (if available)
        # --------------------------------------

        if self.stability_result:

            stability_grade = self.stability_result.get("stability_grade")

            if stability_grade == "LOW":
                throttle_factor *= 0.7
                reason = "LOW_STABILITY_THROTTLE"

        # --------------------------------------
        # Audit
        # --------------------------------------

        log_event(
            f"EXECUTION_ENVELOPE | "
            f"Allowed: {execution_allowed} | "
            f"Throttle: {round(throttle_factor,2)} | "
            f"Reason: {reason}"
        )

        return {
            "execution_allowed": execution_allowed,
            "throttle_factor": round(throttle_factor, 2),
            "reason": reason
        }
