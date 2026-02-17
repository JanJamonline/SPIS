"""
SPIS Momentum Signal Generator

Generates LONG or SHORT signals based on
simple price momentum over a lookback window.
"""

from governance.signal_decay import Signal
from price_module.price_buffer import PriceBuffer
from governance.audit_log import log_event


class MomentumSignalError(Exception):
    pass


class MomentumSignalGenerator:
    def __init__(self, lookback: int = 5, max_valid_seconds: int = 60):
        if lookback <= 1:
            raise MomentumSignalError("Lookback must be greater than 1.")

        self.lookback = lookback
        self.max_valid_seconds = max_valid_seconds

        log_event(
            f"MOMENTUM_SIGNAL_INITIALIZED | Lookback: {lookback} | "
            f"MaxValidSeconds: {max_valid_seconds}"
        )

    def generate(self, price_buffer: PriceBuffer):
        """
        Generates Signal object based on momentum.
        """

        if price_buffer.size() < self.lookback:
            raise MomentumSignalError(
                "Not enough candles in buffer to generate signal."
            )

        candles = price_buffer.get_all()
        recent = candles[-self.lookback:]

        start_price = recent[0].close
        end_price = recent[-1].close

        price_change = end_price - start_price

        # Determine direction
        if price_change > 0:
            direction = "LONG"
        elif price_change < 0:
            direction = "SHORT"
        else:
            raise MomentumSignalError("No price movement detected.")

        # Confidence = normalized momentum magnitude
        magnitude = abs(price_change) / start_price
        confidence = min(1.0, magnitude * 10)  # scaled for demo

        log_event(
            f"MOMENTUM_SIGNAL_GENERATED | Direction: {direction} | "
            f"Confidence: {confidence:.4f}"
        )

        return Signal(
            direction=direction,
            confidence=confidence,
            max_valid_seconds=self.max_valid_seconds,
        )
