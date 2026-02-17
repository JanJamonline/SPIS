"""
SPIS Scenario Intelligence Engine – Phase 13

Purpose:
- Converts predictive probabilities into structured forward scenarios
- Advisory only
- Does NOT modify TA bias
- Does NOT modify confidence
- Does NOT modify execution logic

Outputs:
- Bullish Scenario
- Bearish Scenario
- Sideways Scenario
- Dominant Scenario
"""

class ScenarioIntelligenceEngine:

    def __init__(
        self,
        predictive_outlook,
        pressure_index,
        market_state,
        alignment_strength,
    ):
        self.predictive_outlook = predictive_outlook
        self.pressure_index = pressure_index
        self.market_state = market_state
        self.alignment_strength = alignment_strength

    # ---------------------------------------------------------
    # Internal Helper – Sideways Probability
    # ---------------------------------------------------------

    def _calculate_sideways_probability(self, up_12h, down_12h):
        movement_total = up_12h + down_12h

        if movement_total >= 100:
            return 0.0

        sideways = max(0.0, 100 - movement_total)
        return round(sideways, 2)

    # ---------------------------------------------------------
    # Public Interface
    # ---------------------------------------------------------

    def generate(self):

        if not self.predictive_outlook:
            return None

        up_6h = self.predictive_outlook.get("up_6h", 0)
        down_6h = self.predictive_outlook.get("down_6h", 0)
        up_12h = self.predictive_outlook.get("up_12h", 0)
        down_12h = self.predictive_outlook.get("down_12h", 0)

        sideways_12h = self._calculate_sideways_probability(up_12h, down_12h)

        # -----------------------------------------------------
        # Dominant Scenario Determination
        # -----------------------------------------------------

        scenario_scores = {
            "BULLISH": up_12h,
            "BEARISH": down_12h,
            "SIDEWAYS": sideways_12h,
        }

        dominant = max(scenario_scores, key=scenario_scores.get)

        # -----------------------------------------------------
        # Structured Scenario Output
        # -----------------------------------------------------

        return {
            "bullish_scenario": {
                "probability_6h": up_6h,
                "probability_12h": up_12h,
                "pressure_factor": round(self.pressure_index, 3),
                "alignment_strength": self.alignment_strength,
            },
            "bearish_scenario": {
                "probability_6h": down_6h,
                "probability_12h": down_12h,
                "pressure_factor": round(self.pressure_index, 3),
                "alignment_strength": self.alignment_strength,
            },
            "sideways_scenario": {
                "probability_12h": sideways_12h,
                "pressure_factor": round(self.pressure_index, 3),
                "alignment_strength": self.alignment_strength,
            },
            "dominant_scenario": dominant,
        }
