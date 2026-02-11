"""
SPIS No-Trade & Invalidation Conditions

This module determines when trading is strictly prohibited.
"""

from core.state_machine import SPISState


class NoTradeCondition(Exception):
    pass


class NoTradeEvaluator:
    def __init__(self):
        self.reasons = []

    def evaluate(
        self,
        state: SPISState,
        sufficient_data: bool,
        contradictory_signals: bool,
        regime_risk_high: bool,
        system_integrity_ok: bool,
    ):
        """
        Returns True if trading is allowed.
        Raises NoTradeCondition if trading must be blocked.
        """

        self.reasons.clear()

        # State-based prohibition
        if state in [SPISState.IDLE, SPISState.HALT]:
            self.reasons.append("Trading not allowed in current state.")

        # Data coverage check
        if not sufficient_data:
            self.reasons.append("Insufficient data coverage.")

        # Contradictory signals
        if contradictory_signals:
            self.reasons.append("Contradictory high-confidence signals.")

        # Regime risk
        if regime_risk_high:
            self.reasons.append("Regime transition risk above threshold.")

        # System integrity
        if not system_integrity_ok:
            self.reasons.append("Operational or data integrity breach.")

        if self.reasons:
            raise NoTradeCondition(
                " | ".join(self.reasons)
            )

        return True
