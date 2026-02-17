"""
SPIS Phase 13 — Scenario Intelligence Engine

Purpose:
Evaluate probabilistic scenario dominance using:
- Predictive expansion probabilities
- Structural pressure
- Multi-horizon alignment
- Current market bias

Outputs:
- Bullish scenario metrics
- Bearish scenario metrics
- Sideways scenario probability
- Dominant scenario classification

Advisory only.
Does NOT override trader engine logic.
"""

class ScenarioIntelligenceEngine:

    def __init__(
        self,
        predictive_outlook,
        pressure_index,
        outlook,
        market_state
    ):
        self.predictive_outlook = predictive_outlook
        self.pressure_index = pressure_index
        self.outlook = outlook
        self.market_state = market_state

    # ==========================================================
    # Alignment Strength Calculation
    # ==========================================================

    def _alignment_strength(self):

        aligned = 0

        for tf_bias in self.outlook.values():
            if tf_bias == self.market_state:
                aligned += 1

        return aligned

    # ==========================================================
    # Scenario Evaluation
    # ==========================================================

    def evaluate(self):

        alignment_strength = self._alignment_strength()

        # Default safe fallback
        if not self.predictive_outlook:

            return {
                "bullish_scenario": {
                    "probability_6h": 0,
                    "probability_12h": 0,
                    "pressure_factor": round(self.pressure_index, 3),
                    "alignment_strength": alignment_strength
                },
                "bearish_scenario": {
                    "probability_6h": 0,
                    "probability_12h": 0,
                    "pressure_factor": round(self.pressure_index, 3),
                    "alignment_strength": alignment_strength
                },
                "sideways_scenario": {
                    "probability_12h": 100,
                    "pressure_factor": round(self.pressure_index, 3),
                    "alignment_strength": alignment_strength
                },
                "dominant_scenario": "SIDEWAYS"
            }

        # Extract predictive probabilities
        up_6h = self.predictive_outlook.get("up_6h", 0)
        down_6h = self.predictive_outlook.get("down_6h", 0)
        up_12h = self.predictive_outlook.get("up_12h", 0)
        down_12h = self.predictive_outlook.get("down_12h", 0)

        sideways_12h = max(0, 100 - (up_12h + down_12h))

        bullish_score = up_12h + (alignment_strength * 2)
        bearish_score = down_12h + (alignment_strength * 2)

        if bullish_score > bearish_score and bullish_score > sideways_12h:
            dominant = "BULLISH"
        elif bearish_score > bullish_score and bearish_score > sideways_12h:
            dominant = "BEARISH"
        else:
            dominant = "SIDEWAYS"

        return {
            "bullish_scenario": {
                "probability_6h": round(up_6h, 2),
                "probability_12h": round(up_12h, 2),
                "pressure_factor": round(self.pressure_index, 3),
                "alignment_strength": alignment_strength
            },
            "bearish_scenario": {
                "probability_6h": round(down_6h, 2),
                "probability_12h": round(down_12h, 2),
                "pressure_factor": round(self.pressure_index, 3),
                "alignment_strength": alignment_strength
            },
            "sideways_scenario": {
                "probability_12h": round(sideways_12h, 2),
                "pressure_factor": round(self.pressure_index, 3),
                "alignment_strength": alignment_strength
            },
            "dominant_scenario": dominant
        }
