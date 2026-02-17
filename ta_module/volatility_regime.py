"""
SPIS Volatility Regime Module

Uses rolling standard deviation of close prices
over 20 candles to classify volatility.

Now extended with Regime V2 classification:
- CLEAN_TREND
- EXPANSION
- ACCUMULATION
- DISTRIBUTION
- CHOP

Backward compatible with original implementation.
"""

import pandas as pd
import numpy as np


class VolatilityRegimeDetector:

    def __init__(self, candles: list, window: int = 20):
        """
        candles: list of OHLC dictionaries
        window: rolling std window
        """
        if len(candles) < window:
            raise ValueError("Not enough candles for volatility calculation.")

        self.df = pd.DataFrame(candles)
        self.window = window

        if "close" not in self.df.columns:
            raise ValueError("Candles must contain 'close' field.")

        if "high" not in self.df.columns or "low" not in self.df.columns:
            raise ValueError("Candles must contain 'high' and 'low' fields.")

    # =============================
    # ORIGINAL LOGIC (UNCHANGED)
    # =============================

    def calculate_volatility(self):
        """
        Returns latest rolling standard deviation.
        """
        rolling_std = self.df["close"].rolling(window=self.window).std()

        if rolling_std.isna().all():
            raise ValueError("Not enough data to compute volatility.")

        return float(rolling_std.iloc[-1])

    def analyze_volatility(self):
        """
        Classifies volatility into:
        - LOW_VOL
        - NORMAL_VOL
        - HIGH_VOL
        """

        current_vol = self.calculate_volatility()

        rolling_std = self.df["close"].rolling(window=self.window).std()
        avg_vol = float(rolling_std.mean())

        if avg_vol == 0:
            regime = "NORMAL_VOL"
        else:
            ratio = current_vol / avg_vol

            if ratio < 0.8:
                regime = "LOW_VOL"
            elif ratio > 1.2:
                regime = "HIGH_VOL"
            else:
                regime = "NORMAL_VOL"

        # =============================
        # EXTENDED REGIME V2 LOGIC
        # =============================

        regime_v2 = self._analyze_extended_regime(current_vol, avg_vol)

        return {
            "current_volatility": current_vol,
            "average_volatility": avg_vol,
            "volatility_regime": regime,          # OLD LABEL (unchanged)
            "regime_v2": regime_v2                # NEW LABEL (extended)
        }

    # =============================
    # NEW EXTENDED REGIME ENGINE
    # =============================

    def _analyze_extended_regime(self, current_vol, avg_vol):

        closes = self.df["close"]
        highs = self.df["high"]
        lows = self.df["low"]

        recent_closes = closes.iloc[-self.window:]
        recent_high = float(highs.iloc[-self.window:].max())
        recent_low = float(lows.iloc[-self.window:].min())

        price_range = recent_high - recent_low
        avg_price = float(recent_closes.mean())

        compression_ratio = price_range / avg_price if avg_price != 0 else 0

        # Volatility ratio
        vol_ratio = current_vol / avg_vol if avg_vol != 0 else 1

        # Simple directional slope
        slope = recent_closes.iloc[-1] - recent_closes.iloc[0]

        # =============================
        # REGIME DECISION TREE
        # =============================

        # 1️⃣ Low volatility compression zone
        if vol_ratio < 0.8 and compression_ratio < 0.05:
            if slope > 0:
                return "ACCUMULATION"
            elif slope < 0:
                return "DISTRIBUTION"
            else:
                return "CHOP"

        # 2️⃣ High volatility breakout
        if vol_ratio > 1.3 and compression_ratio > 0.07:
            return "EXPANSION"

        # 3️⃣ Clean directional trend
        if abs(slope) > (current_vol * 2):
            return "CLEAN_TREND"

        # 4️⃣ Normal noisy conditions
        return "CHOP"
