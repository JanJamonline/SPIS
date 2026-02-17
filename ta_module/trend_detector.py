"""
SPIS Trend Detection Module

Detects structure using:
- Higher High (HH)
- Higher Low (HL)
- Lower High (LH)
- Lower Low (LL)

Analyzes last 50 candles by default.
"""


class TrendDetector:

    def __init__(self, candles: list, lookback: int = 50):
        """
        candles: list of OHLC dictionaries
        lookback: number of recent candles to analyze
        """
        if len(candles) < lookback:
            raise ValueError("Not enough candles for trend detection.")

        self.candles = candles[-lookback:]

    def analyze_structure(self):
        highs = [c["high"] for c in self.candles]
        lows = [c["low"] for c in self.candles]

        higher_highs = 0
        lower_highs = 0
        higher_lows = 0
        lower_lows = 0

        for i in range(1, len(highs)):
            if highs[i] > highs[i - 1]:
                higher_highs += 1
            elif highs[i] < highs[i - 1]:
                lower_highs += 1

            if lows[i] > lows[i - 1]:
                higher_lows += 1
            elif lows[i] < lows[i - 1]:
                lower_lows += 1

        # Determine structure bias
        if higher_highs > lower_highs and higher_lows > lower_lows:
            structure = "UPTREND"
        elif lower_highs > higher_highs and lower_lows > higher_lows:
            structure = "DOWNTREND"
        else:
            structure = "SIDEWAYS"

        return {
            "higher_highs": higher_highs,
            "higher_lows": higher_lows,
            "lower_highs": lower_highs,
            "lower_lows": lower_lows,
            "structure": structure
        }
