"""
SPIS Predictive Layer – Phase 2.3
Directional Multi-Factor Transition Engine

Computes:
- Global directional probabilities
- Conditional directional probabilities
  based on:
    - Pressure bucket
    - Trend state
    - Volatility regime

Deterministic statistical modeling.
No ML.
No override of TA.
"""

import json
import os
from collections import defaultdict
from governance.audit_log import log_event


class TransitionMatrix:

    def __init__(self):

        self.data_path = os.path.join(
            "data",
            "predictive_state_history.jsonl"
        )

        if not os.path.exists(self.data_path):
            raise Exception("Predictive dataset not found.")

        log_event("TRANSITION_MATRIX_INITIALIZED")

        self.records = self._load_data()

    # ---------------------------------------------------------
    # Load Dataset
    # ---------------------------------------------------------

    def _load_data(self):

        records = []

        with open(self.data_path, "r", encoding="utf-8") as f:
            for line in f:
                records.append(json.loads(line))

        log_event(
            f"TRANSITION_DATA_LOADED | Records: {len(records)}"
        )

        return records

    # ---------------------------------------------------------
    # Pressure Bucketing
    # ---------------------------------------------------------

    def _pressure_bucket(self, pressure):

        if pressure < 0.33:
            return "LOW"
        elif pressure < 0.66:
            return "MEDIUM"
        return "HIGH"

    # ---------------------------------------------------------
    # Global Directional Probabilities
    # ---------------------------------------------------------

    def compute_global_probabilities(self):

        total = len(self.records)

        up6 = sum(r["expansion_up_6h"] for r in self.records)
        down6 = sum(r["expansion_down_6h"] for r in self.records)

        up12 = sum(r["expansion_up_12h"] for r in self.records)
        down12 = sum(r["expansion_down_12h"] for r in self.records)

        return {
            "up_6h": round((up6 / total) * 100, 2),
            "down_6h": round((down6 / total) * 100, 2),
            "up_12h": round((up12 / total) * 100, 2),
            "down_12h": round((down12 / total) * 100, 2),
        }

    # ---------------------------------------------------------
    # Conditional Directional Probabilities
    # ---------------------------------------------------------

    def compute_conditional_probabilities(self):

        stats = defaultdict(lambda: {
            "count": 0,
            "up6": 0,
            "down6": 0,
            "up12": 0,
            "down12": 0,
        })

        for r in self.records:

            bucket = self._pressure_bucket(
                r["pressure_index"]
            )

            key = (
                bucket,
                r["trend_state"],
                r["volatility_regime"]
            )

            stats[key]["count"] += 1
            stats[key]["up6"] += r["expansion_up_6h"]
            stats[key]["down6"] += r["expansion_down_6h"]
            stats[key]["up12"] += r["expansion_up_12h"]
            stats[key]["down12"] += r["expansion_down_12h"]

        results = {}

        for key, values in stats.items():

            if values["count"] < 50:
                continue  # avoid small sample noise

            results[key] = {
                "count": values["count"],
                "up_6h": round((values["up6"] / values["count"]) * 100, 2),
                "down_6h": round((values["down6"] / values["count"]) * 100, 2),
                "up_12h": round((values["up12"] / values["count"]) * 100, 2),
                "down_12h": round((values["down12"] / values["count"]) * 100, 2),
            }

        log_event("TRANSITION_DIRECTIONAL_CONDITIONAL_COMPUTED")

        return results
