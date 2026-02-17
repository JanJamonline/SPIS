"""
SPIS FA Layer — FA Aggregator

Combines classified news into:

- FA score adjustment (max ±25%)
- Confidence cap
- Risk flag

FA never overrides TA direction.
FA modifies confidence only.
Detinistic.
"""

from datetime import datetime, timezone


class FAAggregator:

    def __init__(self):

        self.max_fa_weight = 25  # 25% influence
        self.base_confidence_cap = 100

    def aggregate(self, classified_headlines, ta_score):

        bullish_score = 0
        bearish_score = 0
        high_risk_count = 0

        for item in classified_headlines:

            category = item["category"]
            severity = item["severity"]

            if category == "HIGH_RISK":
                high_risk_count += 1

            elif category == "BULLISH_SUPPORT":
                bullish_score += severity * 5

            elif category == "BEARISH_SUPPORT":
                bearish_score += severity * 5

        # Cap FA directional adjustment
        net_directional = bullish_score - bearish_score

        if net_directional > self.max_fa_weight:
            net_directional = self.max_fa_weight

        if net_directional < -self.max_fa_weight:
            net_directional = -self.max_fa_weight

        # Confidence cap logic
        confidence_cap = self.base_confidence_cap
        risk_flag = False

        if high_risk_count >= 2:
            confidence_cap = 55
            risk_flag = True
        elif high_risk_count == 1:
            confidence_cap = 65
            risk_flag = True

        # Apply FA adjustment to TA score
        final_score = ta_score + net_directional

        # Enforce cap
        if final_score > confidence_cap:
            final_score = confidence_cap

        if final_score < 0:
            final_score = 0

        if final_score > 100:
            final_score = 100

        return {
            "fa_adjustment": net_directional,
            "confidence_cap": confidence_cap,
            "risk_flag": risk_flag,
            "final_score_after_fa": final_score
        }
