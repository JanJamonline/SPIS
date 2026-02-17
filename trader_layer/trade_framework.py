"""
SPIS Trader Layer — Trade Framework v3 (True Multi-Horizon Support)

Generates:
- Directional trade plan (trend mode)
- Dual-sided range plan (range mode)

⚠️ This framework does NOT fetch price.
⚠️ This framework does NOT initialize PriceManager.
⚠️ Candles must be passed from TraderEngine.

Now supports horizon-based volatility scaling.
Architecture remains intact.
No original logic removed.
"""

from ta_module.volatility_regime import VolatilityRegimeDetector


class TradeFramework:

    def __init__(self, candles: list, horizon_multiplier: float = 1.0):
        """
        candles: List of OHLC dictionaries for a specific timeframe.
        horizon_multiplier: Multiplies volatility buffer for higher horizons.
        """
        if not candles or len(candles) < 30:
            raise ValueError("Insufficient candles for trade framework.")

        self.candles = candles
        self.horizon_multiplier = horizon_multiplier

    # ==========================================================
    # 🔹 Trend Mode (Directional)
    # ==========================================================

    def build_trend_plan(self, direction):

        latest_price = self.candles[-1]["close"]

        vol = VolatilityRegimeDetector(self.candles).analyze_volatility()
        base_buffer = vol["current_volatility"] * 0.8

        buffer = base_buffer * self.horizon_multiplier

        if buffer <= 0:
            return None

        if direction == "BULLISH":
            entry = latest_price
            stop_loss = entry - buffer
            tp1 = entry + (buffer * 1.5)
            tp2 = entry + (buffer * 2.5)

        elif direction == "BEARISH":
            entry = latest_price
            stop_loss = entry + buffer
            tp1 = entry - (buffer * 1.5)
            tp2 = entry - (buffer * 2.5)

        else:
            return None

        return {
            "entry": round(entry, 4),
            "stop_loss": round(stop_loss, 4),
            "tp1": round(tp1, 4),
            "tp2": round(tp2, 4)
        }

    # ==========================================================
    # 🔹 Range Mode (Dual-Sided)
    # ==========================================================

    def build_range_plan(self):

        recent = self.candles[-20:]

        highs = [c["high"] for c in recent]
        lows = [c["low"] for c in recent]

        resistance = max(highs)
        support = min(lows)

        vol = VolatilityRegimeDetector(self.candles).analyze_volatility()
        base_buffer = vol["current_volatility"] * 0.5

        buffer = base_buffer * self.horizon_multiplier

        if buffer <= 0:
            return None

        long_entry = support + buffer
        long_sl = support - buffer
        long_tp1 = resistance - buffer
        long_tp2 = resistance

        short_entry = resistance - buffer
        short_sl = resistance + buffer
        short_tp1 = support + buffer
        short_tp2 = support

        return {
            "range_high": round(resistance, 4),
            "range_low": round(support, 4),
            "long_plan": {
                "entry": round(long_entry, 4),
                "stop_loss": round(long_sl, 4),
                "tp1": round(long_tp1, 4),
                "tp2": round(long_tp2, 4),
            },
            "short_plan": {
                "entry": round(short_entry, 4),
                "stop_loss": round(short_sl, 4),
                "tp1": round(short_tp1, 4),
                "tp2": round(short_tp2, 4),
            }
        }
