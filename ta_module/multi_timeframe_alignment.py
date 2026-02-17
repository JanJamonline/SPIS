"""
SPIS Multi-Timeframe Alignment Module

Aligns:
- 4H MA structure (macro bias)
- 1H RSI momentum (confirmation)
- Range filter

Outputs final directional alignment.
"""

class MultiTimeframeAlignment:

    def __init__(self, ma_4h: dict, rsi_1h: dict, range_result: dict):
        """
        ma_4h: output from MovingAverageCalculator (4H)
        rsi_1h: output from RSICalculator (1H)
        range_result: output from RangeDetector (1H)
        """

        self.ma_4h = ma_4h
        self.rsi_1h = rsi_1h
        self.range_result = range_result

    def analyze_alignment(self):

        macro_bias = self.ma_4h["relationship"]
        momentum = self.rsi_1h["momentum_state"]
        range_state = self.range_result["range_state"]

        if range_state == "RANGE_ACTIVE":
            alignment = "SIDEWAYS"
        elif macro_bias == "BULLISH" and momentum == "BULLISH_MOMENTUM":
            alignment = "BULLISH"
        elif macro_bias == "BEARISH" and momentum == "BEARISH_MOMENTUM":
            alignment = "BEARISH"
        else:
            alignment = "SIDEWAYS"

        return {
            "macro_bias_4h": macro_bias,
            "momentum_1h": momentum,
            "range_state": range_state,
            "final_alignment": alignment
        }
