"""
SPIS Analyzer — v1.0 Frozen Integration

Combines:
- TA Layer
- Regime Adaptive Bias
- News FA Layer
- Economic Calendar Risk Layer
- Confidence Calibration
- Regime-Based Horizon Selection

Deterministic.
No trading logic.
Intelligence framework.
"""

from price_module.price_manager import PriceManager
from ta_module.moving_average import MovingAverageCalculator
from ta_module.rsi import RSICalculator
from ta_module.trend_detector import TrendDetector
from ta_module.volatility_regime import VolatilityRegimeDetector
from ta_module.structure_break import StructureBreakDetector
from ta_module.range_detector import RangeDetector
from ai_layer.bias_aggregator import BiasAggregator

from fa_layer.news_collector import NewsCollector
from fa_layer.news_classifier import NewsClassifier
from fa_layer.fa_aggregator import FAAggregator
from fa_layer.economic_calendar import EconomicCalendar


# ============================================================
# Confidence Calibration Curve
# ============================================================

def calibrate_confidence(raw_score):
    """
    Converts raw TA/FA score into calibrated intelligence confidence.
    Smoothed mapping based on observed backtest behavior.
    """

    if raw_score <= 30:
        return 45
    elif raw_score <= 50:
        return 52
    elif raw_score <= 70:
        return 58
    elif raw_score <= 85:
        return 62
    else:
        return 65


# ============================================================
# Regime-Based Horizon Selector
# ============================================================

def select_horizon(regime_v2):

    mapping = {
        "HIGH_VOL": "24H",
        "EXPANSION": "24H",
        "CLEAN_TREND": "6H",
        "ACCUMULATION": "6H",
        "DISTRIBUTION": "6H",
        "CHOP": "1H",
        "LOW_VOL": "1H",
        None: "1H"
    }

    return mapping.get(regime_v2, "1H")


# ============================================================
# Main Analyzer
# ============================================================

def analyze_sol():

    symbol = "SOL"

    # ---------- TA SECTION ----------

    pm = PriceManager()

    candles_4h = pm.get_ohlc(symbol, "4h", 250)
    candles_1h = pm.get_ohlc(symbol, "1h", 250)

    ma_4h = MovingAverageCalculator(candles_4h).analyze_ma_relationship()

    rsi_1h = RSICalculator(candles_1h).analyze_momentum()
    trend_1h = TrendDetector(candles_1h, 50).analyze_structure()
    vol_1h = VolatilityRegimeDetector(candles_1h).analyze_volatility()
    sb_1h = StructureBreakDetector(candles_1h).analyze_break()

    range_1h = RangeDetector(
        MovingAverageCalculator(candles_1h).analyze_ma_relationship(),
        vol_1h,
        trend_1h
    ).analyze_range()

    ta_result = BiasAggregator(
        ma_4h,
        rsi_1h,
        trend_1h,
        vol_1h,
        sb_1h,
        range_1h
    ).calculate_bias()

    ta_score = ta_result["confidence_score"]
    ta_direction = ta_result["final_bias"]
    regime_v2 = ta_result.get("regime_v2")

    # ---------- NEWS FA SECTION ----------

    collector = NewsCollector()
    classifier = NewsClassifier()
    aggregator = FAAggregator()

    news = collector.fetch_recent_news()
    classified = classifier.classify(news)

    fa_result = aggregator.aggregate(classified, ta_score)

    final_score = fa_result["final_score_after_fa"]
    confidence_cap = fa_result["confidence_cap"]
    risk_flag = fa_result["risk_flag"]

    # ---------- ECONOMIC CALENDAR SECTION ----------

    calendar = EconomicCalendar()
    macro_result = calendar.check_macro_risk()

    if macro_result["macro_risk_active"]:
        confidence_cap = min(confidence_cap, 60)
        risk_flag = True

        if final_score > confidence_cap:
            final_score = confidence_cap

    # ---------- Confidence Calibration ----------

    calibrated_confidence = calibrate_confidence(final_score)

    if calibrated_confidence > confidence_cap:
        calibrated_confidence = confidence_cap

    # ---------- Horizon Selection ----------

    selected_horizon = select_horizon(regime_v2)

    # ---------- Final Intelligence Output ----------

    final_bias = ta_direction

    return {
        # Legacy fields (unchanged)
        "symbol": symbol,
        "ta_bias": ta_direction,
        "ta_score": ta_score,
        "fa_adjustment": fa_result["fa_adjustment"],
        "macro_risk_active": macro_result["macro_risk_active"],
        "macro_event": macro_result["event_name"],
        "confidence_cap": confidence_cap,
        "risk_flag": risk_flag,
        "final_bias": final_bias,
        "final_score": final_score,
        "fa_headline_count": len(classified),

        # New v1 Integrated Intelligence Fields
        "regime_v2": regime_v2,
        "selected_horizon": selected_horizon,
        "calibrated_confidence": calibrated_confidence
    }
