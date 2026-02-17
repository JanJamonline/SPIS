"""
SPIS Price Buffer

Maintains rolling candle memory.
Ensures:
- Chronological integrity
- Fixed maximum size
- No out-of-order data
"""

from collections import deque
from price_module.candle import Candle
from governance.audit_log import log_event


class PriceBufferError(Exception):
    pass


class PriceBuffer:
    def __init__(self, max_length: int = 100):
        if max_length <= 0:
            raise PriceBufferError("Buffer size must be positive.")

        self.max_length = max_length
        self.buffer = deque(maxlen=max_length)

        log_event(f"PRICE_BUFFER_INITIALIZED | MaxLength: {max_length}")

    def add_candle(self, candle: Candle):
        if not isinstance(candle, Candle):
            raise PriceBufferError("Only Candle objects allowed.")

        # Ensure chronological order
        if self.buffer and candle.timestamp <= self.buffer[-1].timestamp:
            raise PriceBufferError("Candle timestamp out of order.")

        self.buffer.append(candle)

        log_event(
            f"PRICE_BUFFER_ADD | Time: {candle.timestamp.isoformat()} | "
            f"Close: {candle.close:.4f}"
        )

    def get_latest(self):
        if not self.buffer:
            return None
        return self.buffer[-1]

    def get_all(self):
        return list(self.buffer)

    def size(self):
        return len(self.buffer)
