"""
SPIS Pullback Precision Engine – Phase 8

Purpose:
Provides defined pullback entry zones when
ActionPlanEngine signals "Pullback Only".

Advisory only.
Does not override TA.
Does not change bias.
"""

import numpy as np


class PullbackPrecisionEngine:

    def __init__(self, candles, bias):

        self.candles = candles
        self.bias = bias

        self.closes = np.array([c["close"] for c in candles])
        self.highs = np.array([c["high"] for c in candles])
        self.lows = np.array([c["low"] for c in candles])

    # ---------------------------------------------------------
    # 🔹 EMA Calculation
    # ---------------------------------------------------------

    def _ema(self, period=20):

        prices = self.closes
        ema = []

        multiplier = 2 / (period + 1)

        ema.append(prices[0])

        for price in prices[1:]:
            ema.append((price - ema[-1]) * multiplier + ema[-1])

        return np.array(ema)

    # ---------------------------------------------------------
    # 🔹 Retracement Zone (Proxy 38–50%)
    # ---------------------------------------------------------

    def _retracement_zone(self):

        recent_high = np.max(self.highs[-50:])
        recent_low = np.min(self.lows[-50:])

        move = recent_high - recent_low

        if self.bias == "BULLISH":
            zone_high = recent_high - (0.382 * move)
            zone_low = recent_high - (0.5 * move)
        else:
            zone_low = recent_low + (0.382 * move)
            zone_high = recent_low + (0.5 * move)

        return zone_low, zone_high

    # ---------------------------------------------------------
    # 🔹 Generate Pullback Plan
    # ---------------------------------------------------------

    def generate_pullback_plan(self):

        ema20 = self._ema(20)[-1]

        zone_low, zone_high = self._retracement_zone()

        # Combine EMA + retracement cluster
        if self.bias == "BULLISH":

            pullback_low = min(zone_low, ema20)
            pullback_high = max(zone_high, ema20)

            invalidation = min(self.lows[-10:])

        else:

            pullback_low = min(zone_low, ema20)
            pullback_high = max(zone_high, ema20)

            invalidation = max(self.highs[-10:])

        return {
            "pullback_zone_low": round(float(pullback_low), 4),
            "pullback_zone_high": round(float(pullback_high), 4),
            "invalidation_level": round(float(invalidation), 4)
        }
