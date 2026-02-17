"""
SPIS Trade Risk Classifier – Phase 9

Purpose:
Classifies trade risk level without overriding direction.
Advisory layer only.

Inputs:
- aggression level
- macro state
- confidence score
- alignment strength

Outputs:
- trade_risk_level
- trade_risk_score
- trade_risk_factors
"""

class TradeRiskClassifier:

    def __init__(
        self,
        aggression,
        macro_state,
        confidence,
        alignment_strength
    ):
        self.aggression = aggression
        self.macro_state = macro_state
        self.confidence = confidence
        self.alignment_strength = alignment_strength

    # ---------------------------------------------------------
    # Public Method
    # ---------------------------------------------------------

    def classify(self):

        risk_score = 0
        risk_factors = []

        # --------------------------------------------
        # Aggression Risk
        # --------------------------------------------

        if self.aggression == "High":
            risk_score += 30
            risk_factors.append("High Aggression")

        elif self.aggression == "Normal":
            risk_score += 20
            risk_factors.append("Normal Aggression")

        elif self.aggression == "Reduced":
            risk_score += 10

        elif self.aggression == "Low":
            risk_score += 5

        # --------------------------------------------
        # Macro Risk
        # --------------------------------------------

        if self.macro_state == "ELEVATED":
            risk_score += 15
            risk_factors.append("Elevated Macro Risk")

        elif self.macro_state == "HIGH":
            risk_score += 30
            risk_factors.append("High Macro Risk")

        elif self.macro_state == "CRISIS":
            risk_score += 50
            risk_factors.append("Crisis Macro Conditions")

        # --------------------------------------------
        # Low Confidence Risk
        # --------------------------------------------

        if self.confidence < 50:
            risk_score += 20
            risk_factors.append("Low Confidence")

        elif self.confidence < 65:
            risk_score += 10

        # --------------------------------------------
        # Weak Alignment Risk
        # --------------------------------------------

        if self.alignment_strength <= 1:
            risk_score += 25
            risk_factors.append("Weak Multi-Horizon Alignment")

        elif self.alignment_strength == 2:
            risk_score += 10

        # --------------------------------------------
        # Final Classification
        # --------------------------------------------

        if risk_score >= 80:
            risk_level = "EXTREME"

        elif risk_score >= 60:
            risk_level = "HIGH"

        elif risk_score >= 35:
            risk_level = "MODERATE"

        else:
            risk_level = "LOW"

        # IMPORTANT: returning keys expected by TraderEngine

        return {
            "trade_risk_level": risk_level,
            "trade_risk_score": risk_score,
            "trade_risk_factors": risk_factors
        }
