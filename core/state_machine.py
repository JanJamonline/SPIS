"""
SPIS Core State Machine

SPIS must operate in exactly one state at all times.
Transitions must be deterministic and logged.
"""

from enum import Enum
from governance.audit_log import log_event


class SPISState(Enum):
    IDLE = "Idle"
    OBSERVE = "Observe"
    ENGAGE = "Engage"
    REDUCE = "Reduce"
    HALT = "Halt"


class InvalidStateTransition(Exception):
    pass


class StateMachine:
    def __init__(self):
        self.current_state = SPISState.IDLE
        log_event(f"System initialized in state: {self.current_state.value}")

    def get_state(self):
        return self.current_state

    def transition_to(self, new_state: SPISState):
        """
        Deterministic transition logic.
        """

        if not isinstance(new_state, SPISState):
            raise InvalidStateTransition("Invalid state type.")

        # HALT is terminal unless explicitly reset (not allowed in v1.0)
        if self.current_state == SPISState.HALT:
            raise InvalidStateTransition("Cannot transition out of HALT state.")

        # Deterministic rules
        allowed_transitions = {
            SPISState.IDLE: [SPISState.OBSERVE],
            SPISState.OBSERVE: [SPISState.ENGAGE, SPISState.IDLE],
            SPISState.ENGAGE: [SPISState.REDUCE, SPISState.HALT],
            SPISState.REDUCE: [SPISState.OBSERVE, SPISState.HALT],
        }

        if new_state not in allowed_transitions.get(self.current_state, []):
            raise InvalidStateTransition(
                f"Transition from {self.current_state.value} "
                f"to {new_state.value} is not allowed."
            )

        log_event(
            f"State transition: {self.current_state.value} → {new_state.value}"
        )

        self.current_state = new_state
