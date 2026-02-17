"""
SPIS Predictive Layer – Phase 1.6
Directional Enhanced Historical State Recorder

Includes:
- Trend (1H)
- Volatility Regime (1H)
- MA Relationship (4H)
- Structure Break (1H)
- RSI Momentum (1H)
- Structural Pressure Index
- Directional Expansion Labels (UP / DOWN 6H & 12H)

No override of TA.
Pure statistical feature engineering.
"""

import os
import json
from typing import List, Dict

from data_sources.binance_source import BinanceSource
from governance.audit_log import log_event

from ta_module.moving_average import MovingAverageCalculator
from ta_module.rsi import RSICalculator
from ta_module.trend_detector import TrendDetector
from ta_module.volatility_regime import VolatilityRegimeDetector
from ta_module.structure_break import StructureBreakDetector

from ai_layer.structural_pressure_engine import StructuralPressureEngine


class StateHistoryRecorder:

    def __init__(
        self,
        symbol: str = "SOL",
        expansion_threshold: float = 0.05
    ):
        self.symbol = symbol
        self.timeframe = "1h"
        self.expansion_threshold = expansion_threshold
        self.source = BinanceSource()

        self.output_path = os.path.join(
            "data",
            "predictive_state_history.jsonl"
        )

        os.makedirs("data", exist_ok=True)

        log_event(
            f"PREDICTIVE_STATE_RECORDER_INITIALIZED | "
            f"Symbol: {symbol}"
        )

    # ---------------------------------------------------------
    # Directional Expansion Label
    # ---------------------------------------------------------

    def _label_expansion_directional(
        self,
        candles: List[Dict],
        index: int,
        forward_window: int
    ):

        current_close = candles[index]["close"]

        max_forward_high = current_close
        min_forward_low = current_close

        for i in range(1, forward_window + 1):

            if index + i >= len(candles):
                break

            forward_high = candles[index + i]["high"]
            forward_low = candles[index + i]["low"]

            if forward_high > max_forward_high:
                max_forward_high = forward_high

            if forward_low < min_forward_low:
                min_forward_low = forward_low

        up_move = (max_forward_high - current_close) / current_close
        down_move = (current_close - min_forward_low) / current_close

        up_label = 1 if up_move >= self.expansion_threshold else 0
        down_label = 1 if down_move >= self.expansion_threshold else 0

        return up_label, down_label

    # ---------------------------------------------------------
    # Build Enhanced Dataset
    # ---------------------------------------------------------

    def build_dataset(
        self,
        start_date: str,
        end_date: str
    ):

        log_event(
            f"PREDICTIVE_DATA_BUILD_STARTED | "
            f"Start: {start_date} | End: {end_date}"
        )

        candles_1h = self.source.get_historical_ohlc(
            self.symbol,
            "1h",
            start_date,
            end_date
        )

        candles_4h = self.source.get_historical_ohlc(
            self.symbol,
            "4h",
            start_date,
            end_date
        )

        if len(candles_1h) < 300:
            raise Exception("Insufficient historical data.")

        total_records = 0

        with open(self.output_path, "w", encoding="utf-8") as f:

            for i in range(300, len(candles_1h)):

                if i + 12 >= len(candles_1h):
                    break

                window_1h = candles_1h[i-250:i]
                window_4h = candles_4h[-250:] if len(candles_4h) >= 250 else candles_4h

                ma_4h = MovingAverageCalculator(window_4h).analyze_ma_relationship()
                rsi_1h = RSICalculator(window_1h).analyze_momentum()
                trend_1h = TrendDetector(window_1h, 50).analyze_structure()
                vol_1h = VolatilityRegimeDetector(window_1h).analyze_volatility()
                sb_1h = StructureBreakDetector(window_1h).analyze_break()

                pressure_engine = StructuralPressureEngine(
                    ma_4h,
                    rsi_1h,
                    trend_1h,
                    vol_1h,
                    sb_1h
                )

                pressure = pressure_engine.calculate_pressure()

                up6, down6 = self._label_expansion_directional(candles_1h, i, 6)
                up12, down12 = self._label_expansion_directional(candles_1h, i, 12)

                record = {
                    "timestamp": candles_1h[i]["timestamp"].isoformat(),
                    "trend_state": trend_1h.get("structure"),
                    "volatility_regime": vol_1h.get("volatility_regime"),
                    "ma_relationship": ma_4h.get("relationship"),
                    "structure_break": sb_1h.get("structure_break"),
                    "rsi_momentum": rsi_1h.get("momentum_state"),
                    "pressure_index": pressure.get("pressure_index"),
                    "expansion_up_6h": up6,
                    "expansion_down_6h": down6,
                    "expansion_up_12h": up12,
                    "expansion_down_12h": down12,
                }

                f.write(json.dumps(record) + "\n")
                total_records += 1

        log_event(
            f"PREDICTIVE_DATA_BUILD_COMPLETED | Records: {total_records}"
        )

        print(
            f"Directional dataset built successfully. "
            f"Total records: {total_records}"
        )
