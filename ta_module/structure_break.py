"""
SPIS Structure Break Module

Detects break of recent swing high or swing low.

Reference:
- Last 20 candles high/low
"""

class StructureBreakDetector:

    def __init__(self, candles: list, lookback: int = 20):
        """
        candles: list of OHLC dictionaries
        lookback: number of candles to define swing range
        """
        if len(candles) <= lookback:
            raise ValueError("Not enough candles for structure break detection.")

        self.candles = candles
        self.lookback = lookback

    def analyze_break(self):
        """
        Detects if latest close breaks above/below previous range.
        """

        recent_candles = self.candles[-(self.lookback + 1):-1]
        latest_candle = self.candles[-1]

        previous_high = max(c["high"] for c in recent_candles)
        previous_low = min(c["low"] for c in recent_candles)

        latest_close = latest_candle["close"]

        if latest_close > previous_high:
            break_type = "BREAK_UP"
        elif latest_close < previous_low:
            break_type = "BREAK_DOWN"
        else:
            break_type = "NO_BREAK"

        return {
            "previous_high": previous_high,
            "previous_low": previous_low,
            "latest_close": latest_close,
            "structure_break": break_type
        }
