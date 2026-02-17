"""
SPIS Signal Integrity Engine – Phase 1

Observational intelligence layer.

Measures internal signal quality without modifying bias logic.

This module does NOT:
- Change direction
- Change confidence
- Modify thresholds
- Interact with trading logic

It only measures structural integrity.
"""

import math


class SignalIntegrityEngine:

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
    # Direction Extraction
    # ---------------------------------------------------------
    def _extract_directional_votes(self):

        bull = 0
        bear = 0
        total = 0

        # MA
        rel = self.ma_4h.get("relationship")
        if rel == "BULLISH":
            bull += 1
            total += 1
        elif rel == "BEARISH":
            bear += 1
            total += 1

        # Structure
        structure = self.trend_1h.get("structure")
        if structure == "UPTREND":
            bull += 1
            total += 1
        elif structure == "DOWNTREND":
            bear += 1
            total += 1

        # RSI Momentum
        momentum = self.rsi_1h.get("momentum_state")
        if momentum == "BULLISH_MOMENTUM":
            bull += 1
            total += 1
        elif momentum == "BEARISH_MOMENTUM":
            bear += 1
            total += 1

        # Structure Break
        sb = self.structure_break_1h.get("structure_break")
        if sb == "BREAK_UP":
            bull += 1
            total += 1
        elif sb == "BREAK_DOWN":
            bear += 1
            total += 1

        return bull, bear, total

    # ---------------------------------------------------------
    # Entropy Calculation (Normalized 0–1)
    # ---------------------------------------------------------
    def _calculate_entropy(self, bull, bear):

        total = bull + bear
        if total == 0:
            return 0.0

        p = bull / total
        q = bear / total

        entropy = 0.0

        if p > 0:
            entropy -= p * math.log(p, 2)
        if q > 0:
            entropy -= q * math.log(q, 2)

        # Max entropy for binary distribution is 1 (when p = q = 0.5)
        return min(1.0, entropy)

    # ---------------------------------------------------------
    # Public Interface
    # ---------------------------------------------------------
    def calculate_integrity(self, bullish_score, bearish_score):

        bull, bear, total = self._extract_directional_votes()

        if total == 0:
            return {
                "agreement_score": 0.0,
                "contradiction_score": 0.0,
                "entropy": 0.0,
                "stability_score": 0.0,
                "integrity_index": 0.0,
            }

        # Agreement
        agreement_score = max(bull, bear) / total

        # Contradiction
        contradiction_score = min(bull, bear) / total

        # Entropy
        entropy = self._calculate_entropy(bull, bear)

        # Stability (based on dominance strength)
        total_score = bullish_score + bearish_score
        if total_score == 0:
            stability_score = 0.0
        else:
            stability_score = abs(bullish_score - bearish_score) / total_score

        # Composite Integrity Index (Fixed Weights)
        integrity_index = (
            0.35 * agreement_score
            - 0.25 * contradiction_score
            - 0.20 * entropy
            + 0.20 * stability_score
        )

        integrity_index = max(0.0, min(1.0, integrity_index))

        return {
            "agreement_score": round(agreement_score, 4),
            "contradiction_score": round(contradiction_score, 4),
            "entropy": round(entropy, 4),
            "stability_score": round(stability_score, 4),
            "integrity_index": round(integrity_index, 4),
        }
