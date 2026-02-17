"""
SPIS Core Engine (Governance + Risk Integrated v1.0)

Includes:
- Freeze enforcement
- Version integrity verification
- No-trade rules
- Signal decay validation
- Regime detection
- Confidence suppression
- Regime transition risk blocking
- Fixed percentage risk enforcement
"""

from governance.freeze import enforce_freeze
from governance.version_integrity import verify_integrity
from governance.no_trade_rules import NoTradeEvaluator
from governance.signal_decay import ExpiredSignalError
from regime.regime_detector import RegimeDetector
from regime.confidence_adjustment import ConfidenceAdjuster
from regime.regime_risk import RegimeRiskModel
from governance.audit_log import log_event
from execution.risk_engine import FixedRiskEngine


class SPISEngine:
    def __init__(self, state_machine, risk_engine: FixedRiskEngine):
        # Governance enforcement
        enforce_freeze()
        verify_integrity()

        self.state_machine = state_machine
        self.risk_engine = risk_engine

        self.no_trade = NoTradeEvaluator()
        self.regime_detector = RegimeDetector()
        self.confidence_adjuster = ConfidenceAdjuster()
        self.regime_risk_model = RegimeRiskModel()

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
        Full governance + risk evaluation pipeline.
        Returns structured decision dictionary.
        """

        current_state = self.state_machine.get_state()

        # Step 1 — Detect regime
        regime = self.regime_detector.detect(regime_efficiency_score)

        # Step 2 — Compute regime transition risk
        risk_score, regime_risk_high = self.regime_risk_model.compute_risk(
            regime,
            regime_efficiency_score,
        )

        # Step 3 — Governance no-trade gate
        try:
            self.no_trade.evaluate(
                state=current_state,
                sufficient_data=sufficient_data,
                contradictory_signals=contradictory_signals,
                regime_risk_high=regime_risk_high,
                system_integrity_ok=system_integrity_ok,
            )
        except Exception as e:
            log_event(f"TRADE_BLOCKED_GOVERNANCE | Reason: {str(e)}")
            return {"status": "BLOCKED", "reason": str(e)}

        # Step 4 — Signal expiration validation
        try:
            base_confidence, direction = signal.get_effective_confidence()
        except ExpiredSignalError:
            log_event("TRADE_BLOCKED_SIGNAL_EXPIRED")
            return {"status": "BLOCKED", "reason": "Signal expired"}

        # Step 5 — Confidence adjustment
        adjusted_confidence = self.confidence_adjuster.adjust(
            base_confidence,
            regime,
        )

        # Step 6 — Risk validation
        position_size = self.risk_engine.calculate_position_size()

        if not self.risk_engine.open_position(position_size):
            log_event("TRADE_BLOCKED_RISK")
            return {
                "status": "BLOCKED",
                "reason": "Risk constraints violated",
            }

        log_event(
            f"TRADE_APPROVED | Direction: {direction} | "
            f"Confidence: {adjusted_confidence:.4f} | "
            f"PositionSize: {position_size:.2f} | "
            f"Regime: {regime.value}"
        )

        return {
            "status": "APPROVED",
            "direction": direction,
            "confidence": adjusted_confidence,
            "regime": regime.value,
            "position_size": position_size,
            "regime_risk_score": risk_score,
        }
