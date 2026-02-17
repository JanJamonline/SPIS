"""
SPIS Report Formatter

Formats analyzer output into clean structured report.
"""

from datetime import datetime


class ReportFormatter:

    @staticmethod
    def format_report(analyzer_output: dict):

        bias_result = analyzer_output["bias_result"]
        details = analyzer_output["details"]

        timestamp = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")

        report = {
            "timestamp": timestamp,
            "symbol": analyzer_output["symbol"],
            "macro_timeframe": analyzer_output["timeframes"]["macro"],
            "confirmation_timeframe": analyzer_output["timeframes"]["confirmation"],
            "final_bias": bias_result["final_bias"],
            "confidence_score": bias_result["confidence_score"],
            "macro_ma_4h": details["ma_4h"]["relationship"],
            "rsi_1h": round(details["rsi_1h"]["rsi"], 2),
            "momentum_1h": details["rsi_1h"]["momentum_state"],
            "trend_1h": details["trend_1h"]["structure"],
            "volatility_1h": details["volatility_1h"]["volatility_regime"],
            "structure_break_1h": details["structure_break_1h"]["structure_break"],
            "range_state_1h": details["range_1h"]["range_state"]
        }

        return report
