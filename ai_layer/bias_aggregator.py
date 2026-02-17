"""
SPIS Bias Aggregator (Regime-Adaptive Version v2)

Intelligence layer that adapts scoring based on detected regime.

This is NOT trading logic.
This is classification refinement.

Now supports regime_v2 overlay without removing legacy logic.
"""

from governance.audit_log import audit_log
from ai_layer.signal_integrity_engine import SignalIntegrityEngine
from ai_layer.structural_pressure_engine import StructuralPressureEngine
from ai_layer.strategic_alignment_engine import StrategicAlignmentEngine


class BiasAggregator:

    def __init__(
        self,
        ma_4h,
        rsi_1h,
        trend_1h,
        volatility_1h,
        structure_break_1h,
        range_1h,
    ):
        self.ma_4h = ma_4h
        self.rsi_1h = rsi_1h
        self.trend_1h = trend_1h
        self.volatility_1h = volatility_1h
        self.structure_break_1h = structure_break_1h
        self.range_1h = range_1h

    # ---------------------------------------------------------
    # Legacy Regime Detection (UNCHANGED)
    # ---------------------------------------------------------
    def _detect_regime(self):

        if self.range_1h["range_state"] == "RANGE":
            return "RANGING"

        if self.volatility_1h["volatility_regime"] == "HIGH_VOL":
            return "HIGH_VOL"

        if self.trend_1h["structure"] in ["UPTREND", "DOWNTREND"]:
            return "TRENDING"

        return "LOW_VOL"

    # ---------------------------------------------------------
    # New Regime v2 Detection (Overlay Only)
    # ---------------------------------------------------------
    def _detect_regime_v2(self):

        if "regime_v2" in self.volatility_1h:
            return self.volatility_1h["regime_v2"]

        return None

    # ---------------------------------------------------------
    # Bias Calculation (UNCHANGED CORE LOGIC)
    # ---------------------------------------------------------
    def calculate_bias(self):

        regime = self._detect_regime()
        regime_v2 = self._detect_regime_v2()

        bullish_score = 0
        bearish_score = 0

        # -------------------------
        # Base Weights (UNCHANGED)
        # -------------------------
        ma_weight = 30
        structure_weight = 25
        rsi_weight = 15
        vol_weight = 10
        break_weight = 10
        range_penalty = 10

        # -------------------------
        # Legacy Regime Adaptation (UNCHANGED)
        # -------------------------
        if regime == "TRENDING":
            structure_weight += 10
            rsi_weight -= 5

        elif regime == "LOW_VOL":
            ma_weight -= 5
            structure_weight -= 5

        elif regime == "RANGING":
            range_penalty += 10

        # -------------------------
        # NEW Regime v2 Adaptive Overlay (UNCHANGED)
        # -------------------------
        if regime_v2:

            if regime_v2 == "CLEAN_TREND":
                structure_weight += 15
                rsi_weight += 5

            elif regime_v2 == "EXPANSION":
                vol_weight += 10
                break_weight += 5

            elif regime_v2 == "ACCUMULATION":
                rsi_weight += 10
                structure_weight -= 5

            elif regime_v2 == "DISTRIBUTION":
                rsi_weight += 10
                structure_weight -= 5

            elif regime_v2 == "CHOP":
                ma_weight -= 5
                structure_weight -= 5
                rsi_weight -= 5

        # -------------------------
        # 1️⃣ MA Bias
        # -------------------------
        if self.ma_4h["relationship"] == "BULLISH":
            bullish_score += ma_weight
        elif self.ma_4h["relationship"] == "BEARISH":
            bearish_score += ma_weight

        # -------------------------
        # 2️⃣ Structure
        # -------------------------
        if self.trend_1h["structure"] == "UPTREND":
            bullish_score += structure_weight
        elif self.trend_1h["structure"] == "DOWNTREND":
            bearish_score += structure_weight

        # -------------------------
        # 3️⃣ RSI Momentum
        # -------------------------
        momentum = self.rsi_1h["momentum_state"]

        if momentum == "BULLISH_MOMENTUM":
            bullish_score += rsi_weight
        elif momentum == "BEARISH_MOMENTUM":
            bearish_score += rsi_weight

        # -------------------------
        # 4️⃣ Volatility Boost
        # -------------------------
        if self.volatility_1h["volatility_regime"] == "HIGH_VOL":
            if bullish_score > bearish_score:
                bullish_score += vol_weight
            elif bearish_score > bullish_score:
                bearish_score += vol_weight

        # -------------------------
        # 5️⃣ Structure Break
        # -------------------------
        sb = self.structure_break_1h["structure_break"]

        if sb == "BREAK_UP":
            bullish_score += break_weight
        elif sb == "BREAK_DOWN":
            bearish_score += break_weight

        # -------------------------
        # 6️⃣ Range Penalty
        # -------------------------
        if regime == "RANGING":
            bullish_score -= range_penalty
            bearish_score -= range_penalty

        bullish_score = max(0, bullish_score)
        bearish_score = max(0, bearish_score)

        difference = abs(bullish_score - bearish_score)

        # Intelligent neutral threshold
        if difference < 15:
            final_bias = "NEUTRAL"
            confidence_score = 40
        else:
            if bullish_score > bearish_score:
                final_bias = "BULLISH"
                confidence_score = bullish_score
            else:
                final_bias = "BEARISH"
                confidence_score = bearish_score

        confidence_score = min(confidence_score, 90)

        audit_log(
            f"BIAS_CALCULATED | Regime: {regime} | RegimeV2: {regime_v2} | "
            f"Bias: {final_bias} | "
            f"Bull: {round(bullish_score,2)} | "
            f"Bear: {round(bearish_score,2)} | "
            f"Confidence: {round(confidence_score,2)}"
        )

        # -----------------------------------------------------
        # Signal Integrity Layer
        # -----------------------------------------------------
        integrity_engine = SignalIntegrityEngine(
            self.ma_4h,
            self.rsi_1h,
            self.trend_1h,
            self.volatility_1h,
            self.structure_break_1h,
        )

        integrity_metrics = integrity_engine.calculate_integrity(
            bullish_score,
            bearish_score
        )

        audit_log(
            f"SIGNAL_INTEGRITY | "
            f"Agreement: {integrity_metrics['agreement_score']} | "
            f"Contradiction: {integrity_metrics['contradiction_score']} | "
            f"Entropy: {integrity_metrics['entropy']} | "
            f"Stability: {integrity_metrics['stability_score']} | "
            f"IntegrityIndex: {integrity_metrics['integrity_index']}"
        )

        # -----------------------------------------------------
        # Structural Pressure Layer
        # -----------------------------------------------------
        pressure_engine = StructuralPressureEngine(
            self.ma_4h,
            self.rsi_1h,
            self.trend_1h,
            self.volatility_1h,
            self.structure_break_1h,
        )

        pressure_metrics = pressure_engine.calculate_pressure()

        audit_log(
            f"STRUCTURAL_PRESSURE | "
            f"Divergence: {pressure_metrics['divergence_pressure']} | "
            f"Compression: {pressure_metrics['compression_pressure']} | "
            f"Break: {pressure_metrics['break_pressure']} | "
            f"Alignment: {pressure_metrics['alignment_pressure']} | "
            f"PressureIndex: {pressure_metrics['pressure_index']}"
        )

        # -----------------------------------------------------
        # Strategic Alignment Layer (NEW – Appended Only)
        # -----------------------------------------------------
        alignment_engine = StrategicAlignmentEngine(
            final_bias,
            confidence_score,
            integrity_metrics,
            pressure_metrics,
        )

        alignment_metrics = alignment_engine.calculate_alignment()

        audit_log(
            f"STRATEGIC_ALIGNMENT | "
            f"Direction: {alignment_metrics['strategic_direction']} | "
            f"Strength: {alignment_metrics['alignment_strength']} | "
            f"Grade: {alignment_metrics['alignment_grade']} | "
            f"CounterRisk: {alignment_metrics['counter_trend_risk']}"
        )

        return {
            "final_bias": final_bias,
            "confidence_score": round(confidence_score, 2),
            "bullish_score": round(bullish_score, 2),
            "bearish_score": round(bearish_score, 2),
            "regime": regime,
            "regime_v2": regime_v2,
            "integrity": integrity_metrics,
            "pressure": pressure_metrics,
            "strategic_alignment": alignment_metrics
        }
