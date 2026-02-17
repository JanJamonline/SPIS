"""
SPIS Range Detection Module

Detects sideways compression using:
- MA compression threshold (1%)
- LOW_VOL regime
- SIDEWAYS structure
"""

class RangeDetector:

    def __init__(
        self,
        ma_result: dict,
        volatility_result: dict,
        trend_result: dict,
        compression_threshold: float = 0.01,
    ):
        """
        ma_result: output from MovingAverageCalculator.analyze_ma_relationship()
        volatility_result: output from VolatilityRegimeDetector.analyze_volatility()
        trend_result: output from TrendDetector.analyze_structure()
        """

        self.ma_result = ma_result
        self.volatility_result = volatility_result
        self.trend_result = trend_result
        self.threshold = compression_threshold

    def analyze_range(self):

        ma20 = self.ma_result["ma20"]
        ma200 = self.ma_result["ma200"]

        if ma200 == 0:
            compression_ratio = 0
        else:
            compression_ratio = abs(ma20 - ma200) / ma200

        volatility_regime = self.volatility_result["volatility_regime"]
        structure = self.trend_result["structure"]

        is_compressed = compression_ratio < self.threshold
        is_low_vol = volatility_regime == "LOW_VOL"
        is_sideways = structure == "SIDEWAYS"

        if is_compressed and is_low_vol and is_sideways:
            range_state = "RANGE_ACTIVE"
        else:
            range_state = "NO_RANGE"

        return {
            "compression_ratio": compression_ratio,
            "is_compressed": is_compressed,
            "volatility_regime": volatility_regime,
            "structure": structure,
            "range_state": range_state,
        }
