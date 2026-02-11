"""
SPIS Regime Detection Module

Detects whether market conditions are:
- TRENDING
- UNCERTAIN (low efficiency)

This module does NOT override signals.
It only classifies environment state.
"""

from enum import Enum


class MarketRegime(Enum):
    TRENDING = "Trending"
    UNCERTAIN = "Uncertain"


class RegimeDetector:
    def __init__(self, efficiency_threshold: float = 0.6):
        """
        efficiency_threshold:
        Value between 0 and 1.
        Below threshold = UNCERTAIN
        Above threshold = TRENDING
        """
        if not (0.0 <= efficiency_threshold <= 1.0):
            raise ValueError("Efficiency threshold must be between 0 and 1.")

        self.efficiency_threshold = efficiency_threshold

    def detect(self, trend_efficiency_score: float) -> MarketRegime:
        """
        trend_efficiency_score: float between 0 and 1
        """

        if not (0.0 <= trend_efficiency_score <= 1.0):
            raise ValueError("Trend efficiency score must be between 0 and 1.")

        if trend_efficiency_score < self.efficiency_threshold:
            return MarketRegime.UNCERTAIN

        return MarketRegime.TRENDING
