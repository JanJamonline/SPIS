"""
SPIS Live Runner – Phase 12.1 (Controlled Monitoring + Escalation)

Purpose:
- Runs TraderEngine in scheduled loop
- Logs outputs
- Monitors stability
- Detects escalation conditions
- Never crashes
- Paper mode only

No execution.
No capital logic.
Monitoring only.
"""

import time
import json
import traceback
from datetime import datetime, timezone

from trader_layer.trader_engine import TraderEngine
from monitoring_layer.decision_stability_monitor import DecisionStabilityMonitor
from monitoring_layer.risk_escalation_monitor import RiskEscalationMonitor


# ==========================================================
# Configuration
# ==========================================================

RUN_INTERVAL_SECONDS = 300
LOG_FILE = "live_monitor_log.jsonl"


# ==========================================================
# Safe Logger
# ==========================================================

def log_to_file(data):
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps(data) + "\n")
    except Exception as e:
        print("Logging failed:", e)


# ==========================================================
# Execution Cycle
# ==========================================================

def run_cycle(engine, escalation_monitor):

    timestamp = datetime.now(timezone.utc).isoformat()

    try:
        result = engine.generate_trader_view()

        escalation = escalation_monitor.evaluate(result)

        log_entry = {
            "timestamp": timestamp,
            "symbol": result.get("symbol"),
            "bias": result.get("current_market_state"),
            "confidence": result.get("confidence"),
            "macro_state": result.get("macro_state"),
            "action": result.get("action_plan", {}).get("primary_action"),
            "execution_style": result.get("action_plan", {}).get("execution_style"),
            "aggression": result.get("action_plan", {}).get("aggression"),
            "risk_level": result.get("trade_risk_level"),
            "risk_score": result.get("trade_risk_score"),
            "stability": result.get("stability"),
            "escalation": escalation
        }

        log_to_file(log_entry)

        print("Cycle completed:", timestamp)
        print("Bias:", log_entry["bias"])
        print("Risk:", log_entry["risk_level"])
        print("Stability:", log_entry["stability"])

        if escalation["escalation_triggered"]:
            print("⚠ ESCALATION ALERT:", escalation["alerts"])

        print("--------------------------------------------------")

    except Exception as e:

        error_entry = {
            "timestamp": timestamp,
            "error": str(e),
            "trace": traceback.format_exc()
        }

        log_to_file(error_entry)
        print("ERROR during cycle:", e)


# ==========================================================
# Main Loop
# ==========================================================

def main():

    print("=== SPIS LIVE RUNNER STARTED ===")
    print("Interval:", RUN_INTERVAL_SECONDS, "seconds")
    print("Logging to:", LOG_FILE)
    print("Press CTRL+C to stop.")
    print("--------------------------------------------------")

    stability_monitor = DecisionStabilityMonitor()
    escalation_monitor = RiskEscalationMonitor()

    engine = TraderEngine(stability_monitor=stability_monitor)

    while True:
        run_cycle(engine, escalation_monitor)
        time.sleep(RUN_INTERVAL_SECONDS)


if __name__ == "__main__":
    main()
