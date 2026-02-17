"""
SPIS Bias Backtester

TA-only validation.
Multi-horizon evaluation.
Confidence bucket analysis.
Bias distribution analysis.
Regime-segmented performance analysis.

No FA.
No macro.
No trading logic.
Pure classification validation.
"""

from datetime import datetime, timedelta, timezone
from price_module.price_manager import PriceManager
from ta_module.moving_average import MovingAverageCalculator
from ta_module.rsi import RSICalculator
from ta_module.trend_detector import TrendDetector
from ta_module.volatility_regime import VolatilityRegimeDetector
from ta_module.structure_break import StructureBreakDetector
from ta_module.range_detector import RangeDetector
from ai_layer.bias_aggregator import BiasAggregator


class BiasBacktester:

    def __init__(self, symbol="SOL"):
        self.symbol = symbol
        self.pm = PriceManager()

        self.horizons = {
            "1h": 1,
            "6h": 6,
            "12h": 12,
            "24h": 24
        }

        self.confidence_buckets = {
            "0-30": {"min": 0, "max": 30, "correct": 0, "total": 0},
            "30-50": {"min": 30, "max": 50, "correct": 0, "total": 0},
            "50-70": {"min": 50, "max": 70, "correct": 0, "total": 0},
            "70-100": {"min": 70, "max": 100, "correct": 0, "total": 0},
        }

        self.bias_distribution = {
            "BULLISH": 0,
            "BEARISH": 0,
            "NEUTRAL": 0
        }

        # NEW: Regime performance tracking
        self.regime_results = {
            horizon: {}
            for horizon in self.horizons
        }

    def _classify_regime(self, candles_slice):

        ma = MovingAverageCalculator(candles_slice).analyze_ma_relationship()
        trend = TrendDetector(candles_slice, 50).analyze_structure()
        vol = VolatilityRegimeDetector(candles_slice).analyze_volatility()

        range_state = RangeDetector(ma, vol, trend).analyze_range()

        if range_state["range_state"] == "RANGE":
            return "RANGING"

        if vol["volatility_regime"] == "HIGH_VOL":
            return "HIGH_VOL"

        if trend["structure"] in ["UPTREND", "DOWNTREND"]:
            return "TRENDING"

        return "LOW_VOL"

    def _generate_bias_from_slice(self, candles_slice):

        ma_4h = MovingAverageCalculator(candles_slice).analyze_ma_relationship()

        rsi_1h = RSICalculator(candles_slice).analyze_momentum()
        trend_1h = TrendDetector(candles_slice, 50).analyze_structure()
        vol_1h = VolatilityRegimeDetector(candles_slice).analyze_volatility()
        sb_1h = StructureBreakDetector(candles_slice).analyze_break()

        range_1h = RangeDetector(
            MovingAverageCalculator(candles_slice).analyze_ma_relationship(),
            vol_1h,
            trend_1h
        ).analyze_range()

        result = BiasAggregator(
            ma_4h,
            rsi_1h,
            trend_1h,
            vol_1h,
            sb_1h,
            range_1h
        ).calculate_bias()

        return result["final_bias"], result["confidence_score"]

    def run_backtest(self):

        print("Fetching 6 months of historical 1H candles...")

        end_date = datetime.now(timezone.utc)
        start_date = end_date - timedelta(days=180)

        candles = self.pm.get_historical(
            self.symbol,
            "1h",
            start_date.strftime("%Y-%m-%d"),
            end_date.strftime("%Y-%m-%d")
        )

        print("Total candles:", len(candles))

        results = {
            horizon: {"correct": 0, "total": 0}
            for horizon in self.horizons
        }

        for i in range(250, len(candles)):

            slice_candles = candles[i-250:i]
            current_close = candles[i]["close"]

            bias, score = self._generate_bias_from_slice(slice_candles)
            regime = self._classify_regime(slice_candles)

            # Track bias distribution
            if bias in self.bias_distribution:
                self.bias_distribution[bias] += 1

            for name, hours_forward in self.horizons.items():

                forward_index = i + hours_forward

                if forward_index >= len(candles):
                    continue

                future_close = candles[forward_index]["close"]
                future_return = (future_close - current_close) / current_close

                is_correct = False

                if bias == "BULLISH" and future_return > 0:
                    is_correct = True

                elif bias == "BEARISH" and future_return < 0:
                    is_correct = True

                elif bias == "NEUTRAL" and abs(future_return) < 0.005:
                    is_correct = True

                results[name]["total"] += 1

                if is_correct:
                    results[name]["correct"] += 1

                # NEW: Regime tracking
                if regime not in self.regime_results[name]:
                    self.regime_results[name][regime] = {"correct": 0, "total": 0}

                self.regime_results[name][regime]["total"] += 1

                if is_correct:
                    self.regime_results[name][regime]["correct"] += 1

                # Confidence bucket analysis only for 1H horizon
                if name == "1h":
                    for bucket in self.confidence_buckets.values():
                        if bucket["min"] <= score < bucket["max"]:
                            bucket["total"] += 1
                            if is_correct:
                                bucket["correct"] += 1
                            break

        print("\n===== BACKTEST RESULTS =====")

        summary = {}

        for name in self.horizons:

            total = results[name]["total"]
            correct = results[name]["correct"]

            accuracy = round((correct / total) * 100, 2) if total > 0 else 0

            summary[name] = {
                "total_signals": total,
                "correct_predictions": correct,
                "accuracy_percent": accuracy
            }

            print(f"{name}: Accuracy = {accuracy}% ({correct}/{total})")

        print("\n===== CONFIDENCE BUCKET ANALYSIS (1H) =====")

        for label, bucket in self.confidence_buckets.items():

            total = bucket["total"]
            correct = bucket["correct"]

            accuracy = round((correct / total) * 100, 2) if total > 0 else 0

            print(f"{label}: {accuracy}% ({correct}/{total})")

        print("\n===== BIAS DISTRIBUTION =====")

        total_bias = sum(self.bias_distribution.values())

        for bias, count in self.bias_distribution.items():
            percent = round((count / total_bias) * 100, 2) if total_bias > 0 else 0
            print(f"{bias}: {percent}% ({count})")

        print("\n===== REGIME PERFORMANCE =====")

        for name in self.horizons:
            print(f"\n--- {name} ---")
            for regime, data in self.regime_results[name].items():
                total = data["total"]
                correct = data["correct"]
                acc = round((correct / total) * 100, 2) if total > 0 else 0
                print(f"{regime}: {acc}% ({correct}/{total})")

        return summary
