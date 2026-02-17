"""
SPIS v1.0 Main Entry Point (Governance + Risk Integrated)
"""

from core.state_machine import StateMachine, SPISState
from core.engine import SPISEngine
from governance.signal_decay import Signal
from execution.risk_engine import FixedRiskEngine


def run_demo():
    print("=== SPIS v1.0 DEMO START ===")

    # Initialize state machine
    sm = StateMachine()
    sm.transition_to(SPISState.OBSERVE)
    sm.transition_to(SPISState.ENGAGE)

    # Initialize risk engine
    risk_engine = FixedRiskEngine(total_capital=10000)

    # Initialize SPIS engine
    engine = SPISEngine(sm, risk_engine)

    # Create sample signal
    signal = Signal(
        direction="LONG",
        confidence=0.9,
        max_valid_seconds=10,
    )

    # Evaluate
    result = engine.evaluate_signal(
        signal=signal,
        sufficient_data=True,
        contradictory_signals=False,
        regime_efficiency_score=0.8,
        system_integrity_ok=True,
    )

    print("\nDecision Output:")
    print(result)

    print("=== SPIS v1.0 DEMO END ===")


if __name__ == "__main__":
    run_demo()
