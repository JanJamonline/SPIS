"""
SPIS Core Engine

This module integrates:
- Freeze enforcement
- State machine
- No-trade rules
- Signal decay validation
- Regime detection
- Confidence suppression

This does NOT execute real trades.
It produces structured decision output.
"""

from governance.freeze import enforce_freeze
from governance.no_trade_rules import NoTradeEvaluator
from governance.signal_decay import ExpiredSignalError
from regime.regime_detector import RegimeDetector
from regime.confidence_adjustment import ConfidenceAdjuster
from governance.audit_log import log_event


class SPISEngine:
    def __init__(self, state_machine):
        enforce_freeze()

        self.state_machine = state_machine
        self.no_trade = NoTradeEvaluator()
        self.regime_detector = RegimeDetector()
        self.confidence_adjuster = ConfidenceAdjuster()

        log_event("SPIS Engine initialized.")

    def evaluate_signal(
        self,
        signal,
        sufficient_data: bool,
        contradictory_signals: bool,
        regime_efficiency_score: float,
        system_integrity_ok: bool,
    ):
        """
        Evaluates a signal through full governance pipeline.
        Returns structured decision dictionary.
        """

        current_state = self.state_machine.get_state()

        # Step 1: No-trade gate
        try:
            self.no_trade.evaluate(
                state=current_state,
                sufficient_data=sufficient_data,
                contradictory_signals=contradictory_signals,
                regime_risk_high=False,
                system_integrity_ok=system_integrity_ok,
            )
        except Exception as e:
            log_event(f"Trade blocked: {str(e)}")
            return {"status": "BLOCKED", "reason": str(e)}

        # Step 2: Signal expiration check
        try:
            base_confidence, direction = signal.get_effective_confidence()
        except ExpiredSignalError as e:
            log_event("Signal expired.")
            return {"status": "BLOCKED", "reason": "Signal expired"}

        # Step 3: Regime detection
        regime = self.regime_detector.detect(regime_efficiency_score)

        # Step 4: Confidence adjustment
        adjusted_confidence = self.confidence_adjuster.adjust(
            base_confidence, regime
        )

        log_event(
            f"Signal evaluated | Direction: {direction} | "
            f"Confidence: {adjusted_confidence:.4f} | Regime: {regime.value}"
        )

        return {
            "status": "APPROVED",
            "direction": direction,
            "confidence": adjusted_confidence,
            "regime": regime.value,
        }
