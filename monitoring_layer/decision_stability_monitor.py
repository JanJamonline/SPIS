"""
SPIS Decision Stability Monitor – Phase 11

Purpose:
- Detect rapid bias flips
- Detect aggression instability
- Detect trade risk instability
- Provide stability grading

This module NEVER overrides trade direction.
It is observational only.

Architecture Safe.
Deterministic.
"""

from collections import deque
from datetime import datetime, timezone


class DecisionStabilityMonitor:

    def __init__(self, max_history=5):
        """
        max_history:
        Number of past decisions to evaluate.
        Recommended: 5 (balanced sensitivity).
        """
        self.max_history = max_history
        self.history = deque(maxlen=max_history)

    # ---------------------------------------------------------
    # 🔹 Record Decision Snapshot
    # ---------------------------------------------------------

    def record(self, bias, aggression, trade_risk_level):
        snapshot = {
            "bias": bias,
            "aggression": aggression,
            "trade_risk_level": trade_risk_level,
            "timestamp": datetime.now(timezone.utc)
        }

        self.history.append(snapshot)

    # ---------------------------------------------------------
    # 🔹 Stability Analysis
    # ---------------------------------------------------------

    def analyze(self):

        if len(self.history) < 2:
            return {
                "stability_grade": "STABLE",
                "flip_count": 0,
                "instability_score": 0.0
            }

        flip_count = 0

        previous = self.history[0]

        for current in list(self.history)[1:]:

            # Bias flip
            if current["bias"] != previous["bias"]:
                flip_count += 1

            # Aggression flip
            if current["aggression"] != previous["aggression"]:
                flip_count += 1

            # Risk level flip
            if current["trade_risk_level"] != previous["trade_risk_level"]:
                flip_count += 1

            previous = current

        # Normalize instability score
        max_possible_flips = (len(self.history) - 1) * 3
        instability_score = flip_count / max_possible_flips if max_possible_flips > 0 else 0.0

        # Grade classification
        if instability_score < 0.15:
            stability_grade = "STABLE"
        elif instability_score < 0.35:
            stability_grade = "WATCH"
        else:
            stability_grade = "UNSTABLE"

        return {
            "stability_grade": stability_grade,
            "flip_count": flip_count,
            "instability_score": round(instability_score, 4)
        }
