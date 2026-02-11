"""
SPIS Regime-Based Confidence Suppression

Regime uncertainty reduces confidence.
Direction is NEVER changed.
"""

from regime.regime_detector import MarketRegime


class ConfidenceAdjuster:
    def __init__(self, suppression_factor: float = 0.5):
        """
        suppression_factor:
        Multiplier applied under UNCERTAIN regime.
        Must be between 0 and 1.
        """
        if not (0.0 <= suppression_factor <= 1.0):
            raise ValueError("Suppression factor must be between 0 and 1.")

        self.suppression_factor = suppression_factor

    def adjust(self, confidence: float, regime: MarketRegime):
        """
        Returns adjusted confidence.
        Does NOT change signal direction.
        """

        if not (0.0 <= confidence <= 1.0):
            raise ValueError("Confidence must be between 0 and 1.")

        if regime == MarketRegime.UNCERTAIN:
            return confidence * self.suppression_factor

        return confidence
