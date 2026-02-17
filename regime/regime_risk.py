"""
SPIS Regime Transition Risk Model (Hybrid)

Computes instability risk based on:
- Regime flip frequency
- Efficiency score volatility
"""

from regime.regime_detector import MarketRegime
from governance.audit_log import log_event


class RegimeRiskModel:
    def __init__(self, flip_weight=0.5, volatility_weight=0.5, risk_threshold=0.6):
        self.flip_weight = flip_weight
        self.volatility_weight = volatility_weight
        self.risk_threshold = risk_threshold

        self.previous_regime = None
        self.previous_efficiency = None
        self.flip_count = 0

    def compute_risk(self, current_regime: MarketRegime, efficiency_score: float):
        """
        Returns:
        (risk_score, regime_risk_high_bool)
        """

        # 1️⃣ Flip Detection
        if self.previous_regime and self.previous_regime != current_regime:
            self.flip_count += 1

        flip_risk = min(1.0, self.flip_count / 5.0)  # normalize

        # 2️⃣ Volatility Detection
        volatility_risk = 0.0
        if self.previous_efficiency is not None:
            delta = abs(efficiency_score - self.previous_efficiency)
            volatility_risk = min(1.0, delta)

        # Hybrid risk score
        risk_score = (
            flip_risk * self.flip_weight +
            volatility_risk * self.volatility_weight
        )

        regime_risk_high = risk_score > self.risk_threshold

        log_event(
            f"REGIME_RISK | Score: {risk_score:.4f} | "
            f"FlipRisk: {flip_risk:.4f} | "
            f"VolatilityRisk: {volatility_risk:.4f} | "
            f"High: {regime_risk_high}"
        )

        # Update history
        self.previous_regime = current_regime
        self.previous_efficiency = efficiency_score

        return risk_score, regime_risk_high
