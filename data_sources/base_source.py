"""
SPIS Base Price Source Interface

Defines the required interface that all
external data sources must implement.
"""

from abc import ABC, abstractmethod


class BasePriceSource(ABC):
    """
    Abstract base class for price sources.
    """

    @abstractmethod
    def get_latest_price(self, symbol: str):
        """
        Returns latest price for given symbol.
        Must return float.
        """
        pass

    @abstractmethod
    def get_ohlc(self, symbol: str, interval: str, limit: int):
        """
        Returns historical OHLC data.

        interval examples:
        - "1h"
        - "4h"

        limit = number of candles

        Must return list of dictionaries:
        [
            {
                "timestamp": datetime,
                "open": float,
                "high": float,
                "low": float,
                "close": float
            }
        ]
        """
        pass
