"""
SPIS Trader Layer — Horizon Forecaster

Converts:
- final_bias
- regime_v2
- calibrated_confidence

Into horizon-specific outlook strength.

This does NOT modify bias.
This is interpretation layer only.
Deterministic.
"""


class HorizonForecaster:

    def __init__(self, bias, regime_v2, confidence):
        self.bias = bias
        self.regime_v2 = regime_v2
        self.confidence = confidence

    def _strength_label(self, multiplier):

        adjusted = self.confidence * multiplier

        if adjusted >= 70:
            return "STRONG"
        elif adjusted >= 50:
            return "MODERATE"
        elif adjusted >= 40:
            return "WEAK"
        else:
            return "VERY_WEAK"

    def generate_outlook(self):

        if self.bias == "NEUTRAL":
            return {
                "1H": "NEUTRAL",
                "6H": "NEUTRAL",
                "12H": "NEUTRAL",
                "24H": "NEUTRAL"
            }

        # Regime-based strength allocation
        if self.regime_v2 == "CLEAN_TREND":
            multipliers = {
                "1H": 0.9,
                "6H": 1.1,
                "12H": 1.1,
                "24H": 1.0
            }

        elif self.regime_v2 == "CHOP":
            multipliers = {
                "1H": 0.7,
                "6H": 0.6,
                "12H": 0.5,
                "24H": 0.4
            }

        elif self.regime_v2 == "EXPANSION":
            multipliers = {
                "1H": 1.2,
                "6H": 1.0,
                "12H": 0.9,
                "24H": 0.8
            }

        else:
            multipliers = {
                "1H": 1.0,
                "6H": 1.0,
                "12H": 1.0,
                "24H": 1.0
            }

        outlook = {}

        for horizon, multiplier in multipliers.items():
            strength = self._strength_label(multiplier)
            outlook[horizon] = f"{self.bias} ({strength})"

        return outlook
