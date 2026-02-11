"""
SPIS Signal Temporal Decay Enforcement

Expired signals are INVALID (not neutral).
Decay may reduce confidence but may never flip direction.
"""

import datetime


class ExpiredSignalError(Exception):
    pass


class Signal:
    def __init__(self, direction: str, confidence: float, max_valid_seconds: int):
        """
        direction: 'LONG' or 'SHORT'
        confidence: 0.0 - 1.0
        max_valid_seconds: maximum lifespan of signal
        """

        if direction not in ["LONG", "SHORT"]:
            raise ValueError("Direction must be LONG or SHORT.")

        if not (0.0 <= confidence <= 1.0):
            raise ValueError("Confidence must be between 0.0 and 1.0.")

        self.direction = direction
        self.confidence = confidence
        self.max_valid_seconds = max_valid_seconds
        self.created_at = datetime.datetime.utcnow()

    def is_expired(self):
        elapsed = (
            datetime.datetime.utcnow() - self.created_at
        ).total_seconds()

        return elapsed > self.max_valid_seconds

    def get_effective_confidence(self):
        """
        Decay reduces confidence over time,
        but NEVER changes direction.
        """

        if self.is_expired():
            raise ExpiredSignalError("Signal has expired and is invalid.")

        elapsed = (
            datetime.datetime.utcnow() - self.created_at
        ).total_seconds()

        decay_ratio = elapsed / self.max_valid_seconds

        # Linear decay
        adjusted_confidence = self.confidence * (1 - decay_ratio)

        return max(0.0, adjusted_confidence), self.direction
