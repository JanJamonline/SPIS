"""
SPIS Strategic Alignment Engine – Phase 3

Controlled advisory layer.

Anchored to bias.
Modulated by integrity and structural pressure.

This module does NOT:
- Override bias
- Modify confidence
- Affect execution logic

It only provides strategic clarity for traders.
"""

class StrategicAlignmentEngine:

    def __init__(
        self,
        final_bias,
        confidence_score,
        integrity_metrics,
        pressure_metrics,
    ):
        self.final_bias = final_bias
        self.confidence_score = confidence_score
        self.integrity_metrics = integrity_metrics
        self.pressure_metrics = pressure_metrics

    def _normalize_confidence(self):
        return min(1.0, self.confidence_score / 90)

    def _calculate_opposing_pressure(self):

        pressure_index = self.pressure_metrics.get("pressure_index", 0.0)

        # Opposing pressure applies only if divergence exists
        divergence = self.pressure_metrics.get("divergence_pressure", 0.0)

        if divergence > 0:
            return pressure_index

        return 0.0

    def calculate_alignment(self):

        if self.final_bias == "NEUTRAL":
            return {
                "strategic_direction": "NEUTRAL",
                "alignment_strength": 0.0,
                "alignment_grade": "LOW",
                "counter_trend_risk": "HIGH",
            }

        confidence_norm = self._normalize_confidence()
        integrity_index = self.integrity_metrics.get("integrity_index", 0.0)
        opposing_pressure = self._calculate_opposing_pressure()

        alignment_strength = (
            0.45 * confidence_norm
            + 0.30 * integrity_index
            + 0.25 * (1 - opposing_pressure)
        )

        alignment_strength = max(0.0, min(1.0, alignment_strength))

        # Alignment Grade
        if alignment_strength >= 0.70:
            alignment_grade = "HIGH"
        elif alignment_strength >= 0.45:
            alignment_grade = "MODERATE"
        else:
            alignment_grade = "LOW"

        # Counter Trend Risk
        if opposing_pressure > 0.6 and integrity_index < 0.5:
            counter_trend_risk = "HIGH"
        elif opposing_pressure > 0.4:
            counter_trend_risk = "MODERATE"
        else:
            counter_trend_risk = "LOW"

        return {
            "strategic_direction": self.final_bias,
            "alignment_strength": round(alignment_strength, 4),
            "alignment_grade": alignment_grade,
            "counter_trend_risk": counter_trend_risk,
        }
