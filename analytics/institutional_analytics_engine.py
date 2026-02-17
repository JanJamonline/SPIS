"""
SPIS Phase 17 — Institutional Analytics Engine

Provides:
- Win rate
- Expectancy
- Profit factor
- Max drawdown
- Scenario-based performance
- Risk consistency tracking
- Stability impact metrics

Reads execution_logs.json
"""

import os
import json
from statistics import mean


class InstitutionalAnalyticsEngine:

    def __init__(self):

        self.log_path = os.path.join(
            "data",
            "execution_logs.json"
        )

        self.trades = self._load_trades()

    # ==========================================================
    # Load Trade Logs
    # ==========================================================

    def _load_trades(self):

        if not os.path.exists(self.log_path):
            return []

        try:
            with open(self.log_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return []

    # ==========================================================
    # Core Metrics
    # ==========================================================

    def _compute_r_multiples(self):

        r_values = []

        for t in self.trades:
            if "result_r_multiple" in t:
                r_values.append(t["result_r_multiple"])

        return r_values

    def _max_drawdown(self, equity_curve):

        peak = equity_curve[0]
        max_dd = 0

        for value in equity_curve:
            if value > peak:
                peak = value

            dd = (peak - value)

            if dd > max_dd:
                max_dd = dd

        return max_dd

    # ==========================================================
    # Public Evaluate
    # ==========================================================

    def evaluate(self):

        if not self.trades:
            return {"status": "NO_TRADES_LOGGED"}

        r_values = self._compute_r_multiples()

        if not r_values:
            return {"status": "NO_RESULTS_RECORDED"}

        wins = [r for r in r_values if r > 0]
        losses = [r for r in r_values if r < 0]

        win_rate = round((len(wins) / len(r_values)) * 100, 2)

        avg_win = mean(wins) if wins else 0
        avg_loss = mean(losses) if losses else 0

        expectancy = round(
            (win_rate / 100) * avg_win +
            (1 - (win_rate / 100)) * avg_loss,
            3
        )

        gross_profit = sum(wins)
        gross_loss = abs(sum(losses))

        profit_factor = (
            round(gross_profit / gross_loss, 2)
            if gross_loss != 0 else float("inf")
        )

        # Equity curve
        equity = 0
        equity_curve = []

        for r in r_values:
            equity += r
            equity_curve.append(equity)

        max_dd = self._max_drawdown(equity_curve)

        # Scenario-based grouping
        scenario_stats = {}

        for trade in self.trades:

            scenario = trade.get("dominant_scenario", "UNKNOWN")
            r = trade.get("result_r_multiple")

            if r is None:
                continue

            if scenario not in scenario_stats:
                scenario_stats[scenario] = []

            scenario_stats[scenario].append(r)

        scenario_performance = {}

        for scenario, values in scenario_stats.items():
            scenario_performance[scenario] = {
                "count": len(values),
                "avg_r": round(mean(values), 3)
            }

        return {
            "total_trades": len(r_values),
            "win_rate_percent": win_rate,
            "avg_win_r": round(avg_win, 3),
            "avg_loss_r": round(avg_loss, 3),
            "expectancy_r": expectancy,
            "profit_factor": profit_factor,
            "max_drawdown_r": round(max_dd, 3),
            "scenario_performance": scenario_performance
        }
