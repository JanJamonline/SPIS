"""
SPIS Predictive Layer – Phase 3
Predictive Model Builder

Builds:
- Global directional probabilities
- Conditional directional probabilities

Saves deterministic model to disk.
No ML.
No overrides.
"""

import json
import os
from predictive_layer.transition_matrix import TransitionMatrix
from governance.audit_log import log_event


class PredictiveModelBuilder:

    def __init__(self):

        self.output_path = os.path.join(
            "data",
            "predictive_model.json"
        )

    def build_and_save_model(self):

        log_event("PREDICTIVE_MODEL_BUILD_STARTED")

        tm = TransitionMatrix()

        global_probs = tm.compute_global_probabilities()
        conditional_probs = tm.compute_conditional_probabilities()

        model = {
            "global": global_probs,
            "conditional": {
                str(key): value
                for key, value in conditional_probs.items()
            }
        }

        with open(self.output_path, "w", encoding="utf-8") as f:
            json.dump(model, f, indent=4)

        log_event("PREDICTIVE_MODEL_BUILD_COMPLETED")

        print("Predictive model saved successfully.")
