"""
SPIS Phase 15 — Execution Risk Envelope

Implements:

1. Soft Risk Throttle
   - Gradually reduces execution aggression when:
     • Risk score elevated
     • Stability degrading
     • Pressure misaligned

2. Hard Kill Switch
   - Blocks execution when:
     • Risk EXTREME
     • Stability CRITICAL
     • Macro severe risk

This module does NOT:
- Modify bias
- Modify trade plan structure
- Modify predictive probabilities

It only governs EXECUTION PERMISSION.
"""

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
        self.stability_result = stability_result or {}
        self.macro_state = macro_state
        self.pressure_index = pressure_index
        self.dominant_scenario = dominant_scenario

    # ==========================================================
    # Soft Throttle Logic
    # ==========================================================

    def _calculate_soft_throttle(self):

        throttle_factor = 1.0

        # Elevated risk reduces execution size
        if self.trade_risk_level == "HIGH":
            throttle_factor *= 0.75

        if self.trade_risk_level == "EXTREME":
            throttle_factor *= 0.50

        # Stability degradation reduces execution
        stability_grade = self.stability_result.get("stability_grade")

        if stability_grade == "LOW":
            throttle_factor *= 0.8

        if stability_grade == "CRITICAL":
            throttle_factor *= 0.6

        # Scenario instability (sideways dominance)
        if self.dominant_scenario == "SIDEWAYS":
            throttle_factor *= 0.85

        # Excess structural pressure with no alignment
        if self.pressure_index > 0.7:
            throttle_factor *= 0.8

        throttle_factor = round(max(0.0, min(1.0, throttle_factor)), 3)

        return throttle_factor

    # ==========================================================
    # Hard Kill Switch Logic
    # ==========================================================

    def _hard_kill_switch(self):

        if self.trade_risk_level == "EXTREME":
            return True, "Trade risk EXTREME"

        if self.macro_state == "CRISIS":
            return True, "Macro crisis environment"

        if self.stability_result.get("stability_grade") == "CRITICAL":
            return True, "Decision stability critical"

        return False, None

    # ==========================================================
    # Public Interface
    # ==========================================================

    def evaluate(self):

        throttle_factor = self._calculate_soft_throttle()

        kill_switch, reason = self._hard_kill_switch()

        execution_permission = not kill_switch

        return {
            "execution_allowed": execution_permission,
            "kill_switch_active": kill_switch,
            "kill_reason": reason,
            "throttle_factor": throttle_factor
        }
