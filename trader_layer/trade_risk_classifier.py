"""
SPIS Trade Risk Classifier – Phase 9 (Production Stable Version)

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

Design Principles:
- Deterministic
- No randomness
- No TA override
- No capital allocation logic
- Governance safe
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
    # 🔹 Aggression Risk Component
    # ---------------------------------------------------------

    def _evaluate_aggression_risk(self, risk_score, risk_factors):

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

        elif self.aggression == "None":
            risk_score += 0

        return risk_score, risk_factors

    # ---------------------------------------------------------
    # 🔹 Macro Risk Component
    # ---------------------------------------------------------

    def _evaluate_macro_risk(self, risk_score, risk_factors):

        if self.macro_state == "ELEVATED":
            risk_score += 15
            risk_factors.append("Elevated Macro Risk")

        elif self.macro_state == "HIGH":
            risk_score += 30
            risk_factors.append("High Macro Risk")

        elif self.macro_state == "CRISIS":
            risk_score += 50
            risk_factors.append("Crisis Macro Conditions")

        elif self.macro_state == "UNAVAILABLE":
            risk_score += 5
            risk_factors.append("Macro Data Unavailable")

        return risk_score, risk_factors

    # ---------------------------------------------------------
    # 🔹 Confidence Risk Component
    # ---------------------------------------------------------

    def _evaluate_confidence_risk(self, risk_score, risk_factors):

        if self.confidence < 50:
            risk_score += 20
            risk_factors.append("Low Confidence")

        elif self.confidence < 65:
            risk_score += 10

        elif self.confidence >= 80:
            risk_score -= 5  # reward strong conviction slightly

        return risk_score, risk_factors

    # ---------------------------------------------------------
    # 🔹 Multi-Horizon Alignment Risk Component
    # ---------------------------------------------------------

    def _evaluate_alignment_risk(self, risk_score, risk_factors):

        if self.alignment_strength <= 1:
            risk_score += 25
            risk_factors.append("Weak Multi-Horizon Alignment")

        elif self.alignment_strength == 2:
            risk_score += 10

        elif self.alignment_strength >= 3:
            risk_score -= 5  # strong alignment reduces risk slightly

        return risk_score, risk_factors

    # ---------------------------------------------------------
    # 🔹 Final Classification Logic
    # ---------------------------------------------------------

    def _classify_risk_level(self, risk_score):

        if risk_score >= 80:
            return "EXTREME"

        elif risk_score >= 60:
            return "HIGH"

        elif risk_score >= 35:
            return "MODERATE"

        else:
            return "LOW"

    # ---------------------------------------------------------
    # 🔹 Public Method
    # ---------------------------------------------------------

    def classify(self):

        risk_score = 0
        risk_factors = []

        # Evaluate components
        risk_score, risk_factors = self._evaluate_aggression_risk(
            risk_score,
            risk_factors
        )

        risk_score, risk_factors = self._evaluate_macro_risk(
            risk_score,
            risk_factors
        )

        risk_score, risk_factors = self._evaluate_confidence_risk(
            risk_score,
            risk_factors
        )

        risk_score, risk_factors = self._evaluate_alignment_risk(
            risk_score,
            risk_factors
        )

        # Ensure floor and cap
        risk_score = max(0, min(100, risk_score))

        risk_level = self._classify_risk_level(risk_score)

        return {
            "trade_risk_level": risk_level,
            "trade_risk_score": risk_score,
            "trade_risk_factors": risk_factors
        }
