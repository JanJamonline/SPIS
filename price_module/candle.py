"""
SPIS Market Data Candle Model

Represents a single OHLC price unit.
Includes validation and integrity checks.
"""

from datetime import datetime


class CandleError(Exception):
    pass


class Candle:
    def __init__(self, timestamp: datetime, open_price: float,
                 high_price: float, low_price: float, close_price: float):

        if not isinstance(timestamp, datetime):
            raise CandleError("Timestamp must be datetime object.")

        if not (low_price <= open_price <= high_price):
            raise CandleError("Open price out of range.")

        if not (low_price <= close_price <= high_price):
            raise CandleError("Close price out of range.")

        if high_price < low_price:
            raise CandleError("High price cannot be less than low price.")

        self.timestamp = timestamp
        self.open = float(open_price)
        self.high = float(high_price)
        self.low = float(low_price)
        self.close = float(close_price)

    def to_dict(self):
        return {
            "timestamp": self.timestamp.isoformat(),
            "open": self.open,
            "high": self.high,
            "low": self.low,
            "close": self.close,
        }
