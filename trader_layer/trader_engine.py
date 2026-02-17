"""
SPIS Trader Engine v4 – True Multi-Horizon Scaling
+ Phase 8 Pullback Precision
+ Phase 9 Risk Classification
+ Phase 11 Decision Stability Monitoring
+ Phase 12 Predictive Expansion Overlay
+ Phase 13 Scenario Intelligence
+ Phase 15 Execution Risk Envelope
+ Phase 16 Execution Logging Engine

Architecture preserved.
No logic removed.
"""

import json
import os

from price_module.price_manager import PriceManager
from spis_analyzer import analyze_sol
from ta_module.moving_average import MovingAverageCalculator
from ta_module.rsi import RSICalculator
from ta_module.trend_detector import TrendDetector
from ta_module.volatility_regime import VolatilityRegimeDetector
from ta_module.structure_break import StructureBreakDetector
from ta_module.range_detector import RangeDetector
from ai_layer.bias_aggregator import BiasAggregator
from trader_layer.trade_framework import TradeFramework

from ai_layer.macro_risk_engine import MacroRiskEngine
from ai_layer.action_plan_engine import ActionPlanEngine
from ai_layer.pullback_precision_engine import PullbackPrecisionEngine
from trader_layer.trade_risk_classifier import TradeRiskClassifier
from monitoring_layer.decision_stability_monitor import DecisionStabilityMonitor
from ai_layer.structural_pressure_engine import StructuralPressureEngine
from ai_layer.scenario_intelligence_engine import ScenarioIntelligenceEngine

from execution.execution_risk_envelope import ExecutionRiskEnvelope
from execution.execution_logger import ExecutionLogger


class TraderEngine:

    def __init__(self, symbol="SOL", stability_monitor=None):

        self.symbol = symbol
        self.pm = PriceManager()
        self.macro_engine = MacroRiskEngine()
        self.stability_monitor = stability_monitor
        self.execution_logger = ExecutionLogger()

        self.timeframe_map = {
            "1H": "1h",
            "6H": "4h",
            "12H": "4h",
            "24H": "4h"
        }

        self.horizon_multiplier = {
            "1H": 1.0,
            "6H": 1.8,
            "12H": 2.5,
            "24H": 3.5
        }

        self.probability_floor = 10

    # ==========================================================
    # Bias Generation
    # ==========================================================

    def _generate_bias_for_timeframe(self, timeframe):

        candles = self.pm.get_ohlc(self.symbol, timeframe, 250)

        ma = MovingAverageCalculator(candles).analyze_ma_relationship()
        rsi = RSICalculator(candles).analyze_momentum()
        trend = TrendDetector(candles, 50).analyze_structure()
        vol = VolatilityRegimeDetector(candles).analyze_volatility()
        sb = StructureBreakDetector(candles).analyze_break()

        range_state = RangeDetector(ma, vol, trend).analyze_range()

        bias_result = BiasAggregator(
            ma, rsi, trend, vol, sb, range_state
        ).calculate_bias()

        return (
            bias_result["final_bias"],
            bias_result["confidence_score"],
            bias_result["bullish_score"],
            bias_result["bearish_score"],
            candles
        )

    def _calculate_probabilities(self, bull_score, bear_score):

        bull_adj = bull_score + self.probability_floor
        bear_adj = bear_score + self.probability_floor
        total = bull_adj + bear_adj

        if total == 0:
            return {"bull": 50.0, "bear": 50.0}

        return {
            "bull": round((bull_adj / total) * 100, 2),
            "bear": round((bear_adj / total) * 100, 2)
        }

    # ==========================================================
    # Public Method
    # ==========================================================

    def generate_trader_view(self):

        base_analysis = analyze_sol()

        market_state = base_analysis["final_bias"]
        regime = base_analysis.get("regime_v2", "UNKNOWN")
        confidence = base_analysis.get(
            "calibrated_confidence",
            base_analysis["final_score"]
        )

        outlook = {}
        trade_plans = {}
        probabilities = {}

        one_hour_candles = self.pm.get_ohlc(self.symbol, "1h", 250)
        four_hour_candles = self.pm.get_ohlc(self.symbol, "4h", 250)

        for horizon in ["1H", "6H", "12H", "24H"]:

            bias, conf, bull_score, bear_score, candles = \
                self._generate_bias_for_timeframe(self.timeframe_map[horizon])

            framework = TradeFramework(
                candles,
                horizon_multiplier=self.horizon_multiplier[horizon]
            )

            if bias == "NEUTRAL":
                plan = framework.build_range_plan()
            else:
                plan = framework.build_trend_plan(bias)

            outlook[horizon] = bias
            trade_plans[horizon] = plan
            probabilities[horizon] = self._calculate_probabilities(
                bull_score,
                bear_score
            )

        # Structural Pressure
        ma_4h = MovingAverageCalculator(four_hour_candles).analyze_ma_relationship()
        rsi_1h = RSICalculator(one_hour_candles).analyze_momentum()
        trend_1h = TrendDetector(one_hour_candles, 50).analyze_structure()
        vol_1h = VolatilityRegimeDetector(one_hour_candles).analyze_volatility()
        sb_1h = StructureBreakDetector(one_hour_candles).analyze_break()

        pressure_engine = StructuralPressureEngine(
            ma_4h, rsi_1h, trend_1h, vol_1h, sb_1h
        )

        pressure = pressure_engine.calculate_pressure()
        pressure_index = pressure["pressure_index"]

        # Scenario Intelligence
        scenario_engine = ScenarioIntelligenceEngine(
            None,
            pressure_index,
            outlook,
            market_state
        )

        scenario_result = scenario_engine.evaluate()

        # Macro Risk
        macro_result = self.macro_engine.evaluate_macro_risk()
        macro_state = macro_result["macro_state"]

        # Action Plan
        action_engine = ActionPlanEngine(
            market_state,
            confidence,
            macro_state,
            outlook
        )

        action_plan = action_engine.generate_plan()

        # Risk Classification
        alignment_strength = sum(
            1 for tf in outlook.values() if tf == market_state
        )

        risk_classifier = TradeRiskClassifier(
            aggression=action_plan["aggression"],
            macro_state=macro_state,
            confidence=confidence,
            alignment_strength=alignment_strength
        )

        risk_result = risk_classifier.classify()

        # Execution Envelope
        execution_envelope = ExecutionRiskEnvelope(
            trade_risk_level=risk_result["trade_risk_level"],
            trade_risk_score=risk_result["trade_risk_score"],
            stability_result=None,
            macro_state=macro_state,
            pressure_index=pressure_index,
            dominant_scenario=scenario_result["dominant_scenario"]
        )

        execution_control = execution_envelope.evaluate()

        # 🔹 PHASE 16 LOGGING
        self.execution_logger.log_execution(
            symbol=self.symbol,
            market_state=market_state,
            confidence=confidence,
            trade_risk_level=risk_result["trade_risk_level"],
            trade_risk_score=risk_result["trade_risk_score"],
            macro_state=macro_state,
            pressure_index=pressure_index,
            scenario_result=scenario_result,
            execution_control=execution_control
        )

        return {
            "symbol": self.symbol,
            "current_market_state": market_state,
            "regime": regime,
            "confidence": confidence,
            "outlook": outlook,
            "trade_plans": trade_plans,
            "probabilities": probabilities,
            "macro_state": macro_state,
            "action_plan": action_plan,
            "trade_risk_level": risk_result["trade_risk_level"],
            "trade_risk_score": risk_result["trade_risk_score"],
            "scenario_intelligence": scenario_result,
            "pressure_index": pressure_index,
            "execution_control": execution_control
        }
