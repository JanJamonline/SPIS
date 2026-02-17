"""
SPIS Phase 16 – Execution Logging Engine
Institutional Grade Decision Snapshot Logging

Purpose:
- Log every execution decision
- Store structural state at time of execution
- Persist to disk
- Enable post-trade analytics

No execution logic modification.
Pure logging layer.
"""

import os
import json
from datetime import datetime


class ExecutionLogger:

    def __init__(self, log_directory="data"):

        self.log_directory = log_directory
        self.log_file = os.path.join(self.log_directory, "execution_log.json")

        if not os.path.exists(self.log_directory):
            os.makedirs(self.log_directory)

        if not os.path.exists(self.log_file):
            with open(self.log_file, "w", encoding="utf-8") as f:
                json.dump([], f)

    # ==========================================================
    # Log Execution Snapshot
    # ==========================================================

    def log_execution(
        self,
        symbol,
        market_state,
        confidence,
        trade_risk_level,
        trade_risk_score,
        macro_state,
        pressure_index,
        scenario_result,
        execution_control
    ):

        snapshot = {
            "timestamp": datetime.utcnow().isoformat(),
            "symbol": symbol,
            "market_state": market_state,
            "confidence": confidence,
            "trade_risk_level": trade_risk_level,
            "trade_risk_score": trade_risk_score,
            "macro_state": macro_state,
            "pressure_index": round(pressure_index, 4),
            "scenario_intelligence": scenario_result,
            "execution_control": execution_control
        }

        try:
            with open(self.log_file, "r", encoding="utf-8") as f:
                data = json.load(f)

            data.append(snapshot)

            with open(self.log_file, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=4)

        except Exception:
            # Never break execution if logging fails
            pass
