"""
SPIS Structural Pressure Engine – Phase 2

Observational predictive layer.

Measures structural tension and expansion pressure.

This module does NOT:
- Modify bias
- Modify confidence
- Interact with execution logic

It only measures structural energy building in the system.
"""

class StructuralPressureEngine:

    def __init__(
        self,
        ma_4h,
        rsi_1h,
        trend_1h,
        volatility_1h,
        structure_break_1h,
    ):
        self.ma_4h = ma_4h
        self.rsi_1h = rsi_1h
        self.trend_1h = trend_1h
        self.volatility_1h = volatility_1h
        self.structure_break_1h = structure_break_1h

    # ---------------------------------------------------------
    # Divergence Pressure
    # ---------------------------------------------------------
    def _divergence_pressure(self):

        trend = self.trend_1h.get("structure")
        momentum = self.rsi_1h.get("momentum_state")

        if trend == "UPTREND" and momentum == "BEARISH_MOMENTUM":
            return 1.0

        if trend == "DOWNTREND" and momentum == "BULLISH_MOMENTUM":
            return 1.0

        return 0.0

    # ---------------------------------------------------------
    # Volatility Compression Pressure
    # ---------------------------------------------------------
    def _compression_pressure(self):

        vol = self.volatility_1h.get("volatility_regime")
        trend = self.trend_1h.get("structure")

        if vol == "LOW_VOL" and trend in ["UPTREND", "DOWNTREND"]:
            return 1.0

        return 0.0

    # ---------------------------------------------------------
    # Break Instability Pressure
    # ---------------------------------------------------------
    def _break_pressure(self):

        sb = self.structure_break_1h.get("structure_break")
        ma = self.ma_4h.get("relationship")

        if sb == "BREAK_UP" and ma == "BEARISH":
            return 1.0

        if sb == "BREAK_DOWN" and ma == "BULLISH":
            return 1.0

        return 0.0

    # ---------------------------------------------------------
    # Alignment Expansion Pressure
    # ---------------------------------------------------------
    def _alignment_pressure(self):

        bull = 0
        bear = 0

        # MA
        if self.ma_4h.get("relationship") == "BULLISH":
            bull += 1
        elif self.ma_4h.get("relationship") == "BEARISH":
            bear += 1

        # Trend
        if self.trend_1h.get("structure") == "UPTREND":
            bull += 1
        elif self.trend_1h.get("structure") == "DOWNTREND":
            bear += 1

        # RSI
        if self.rsi_1h.get("momentum_state") == "BULLISH_MOMENTUM":
            bull += 1
        elif self.rsi_1h.get("momentum_state") == "BEARISH_MOMENTUM":
            bear += 1

        # Break
        if self.structure_break_1h.get("structure_break") == "BREAK_UP":
            bull += 1
        elif self.structure_break_1h.get("structure_break") == "BREAK_DOWN":
            bear += 1

        if bull == 4 or bear == 4:
            return 1.0

        if bull >= 3 or bear >= 3:
            return 0.75

        if bull >= 2 or bear >= 2:
            return 0.5

        return 0.0

    # ---------------------------------------------------------
    # Public Interface
    # ---------------------------------------------------------
    def calculate_pressure(self):

        divergence = self._divergence_pressure()
        compression = self._compression_pressure()
        break_pressure = self._break_pressure()
        alignment = self._alignment_pressure()

        pressure_index = (
            0.30 * divergence
            + 0.25 * compression
            + 0.20 * break_pressure
            + 0.25 * alignment
        )

        pressure_index = max(0.0, min(1.0, pressure_index))

        return {
            "divergence_pressure": round(divergence, 4),
            "compression_pressure": round(compression, 4),
            "break_pressure": round(break_pressure, 4),
            "alignment_pressure": round(alignment, 4),
            "pressure_index": round(pressure_index, 4),
        }
