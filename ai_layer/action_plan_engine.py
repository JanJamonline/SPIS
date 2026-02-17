"""
SPIS Action Plan Engine – Phase 7 (Pullback Precision Upgrade)

Enhancements:
- Aggression scales with timeframe alignment
- Macro risk modulates aggression downward
- Pullback logic clarified (advisory only)
- No TA override
- No core logic removed
- Advisory layer only
"""

class ActionPlanEngine:

    def __init__(self, bias, confidence, macro_state, outlook):

        self.bias = bias
        self.confidence = confidence
        self.macro_state = macro_state
        self.outlook = outlook  # {"1H":..., "6H":..., etc.}

    # ---------------------------------------------------------
    # 🔹 Alignment Strength Calculation
    # ---------------------------------------------------------

    def _calculate_alignment_strength(self):

        if self.bias == "NEUTRAL":
            return 0

        agreement = 0

        for tf_bias in self.outlook.values():
            if tf_bias == self.bias:
                agreement += 1

        return agreement

    # ---------------------------------------------------------
    # 🔹 Base Aggression From Alignment
    # ---------------------------------------------------------

    def _base_aggression_from_alignment(self, agreement):

        if agreement <= 1:
            return "Low"
        elif agreement == 2:
            return "Reduced"
        elif agreement == 3:
            return "Normal"
        else:
            return "High"

    # ---------------------------------------------------------
    # 🔹 Macro Adjustment
    # ---------------------------------------------------------

    def _apply_macro_adjustment(self, aggression):

        order = ["None", "Low", "Reduced", "Normal", "High"]

        if aggression not in order:
            return aggression

        idx = order.index(aggression)

        if self.macro_state == "ELEVATED":
            idx = max(1, idx - 1)

        elif self.macro_state == "HIGH":
            idx = 1  # Force Low

        elif self.macro_state == "CRISIS":
            return "None"

        return order[idx]

    # ---------------------------------------------------------
    # 🔹 Pullback Advisory Description
    # ---------------------------------------------------------

    def _pullback_guidance(self):

        if self.bias == "BULLISH":
            return (
                "Enter only on retracements toward support zones "
                "(recent higher low, VWAP, MA support). "
                "Avoid breakout entries."
            )

        if self.bias == "BEARISH":
            return (
                "Enter only on retracements toward resistance zones "
                "(recent lower high, VWAP, MA resistance). "
                "Avoid breakdown chasing."
            )

        return "No directional pullback guidance."

    # ---------------------------------------------------------
    # 🔹 Public Plan Generator
    # ---------------------------------------------------------

    def generate_plan(self):

        if self.bias == "NEUTRAL":
            return {
                "primary_action": "WAIT",
                "execution_style": "Range Monitoring",
                "aggression": "Low",
                "avoid": "Breakout Chasing",
                "guidance": "Wait for structural breakout confirmation."
            }

        primary_action = "GO LONG" if self.bias == "BULLISH" else "GO SHORT"

        agreement = self._calculate_alignment_strength()

        base_aggression = self._base_aggression_from_alignment(agreement)

        final_aggression = self._apply_macro_adjustment(base_aggression)

        if final_aggression == "None":
            return {
                "primary_action": "WAIT",
                "execution_style": "Macro Protection Mode",
                "aggression": "None",
                "avoid": "All Trades",
                "guidance": "Macro crisis detected. Preserve capital."
            }

        if agreement <= 1:
            execution_style = "Pullback Only"
            guidance = self._pullback_guidance()
        else:
            execution_style = "Trend Continuation"
            guidance = "Follow confirmed trend structure. Breakout entries allowed."

        return {
            "primary_action": primary_action,
            "execution_style": execution_style,
            "aggression": final_aggression,
            "avoid": "Counter-Trend Trades",
            "guidance": guidance
        }
