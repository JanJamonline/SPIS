"""
SPIS Simulated Price Feed

Generates synthetic price candles
for architecture testing.
"""

import random
from datetime import datetime, timedelta
from price_module.candle import Candle
from governance.audit_log import log_event


class PriceFeedSimulator:
    def __init__(self, start_price: float = 100.0, volatility: float = 1.0):
        self.current_price = start_price
        self.volatility = volatility
        self.current_time = datetime.utcnow()

        log_event("PRICE_FEED_SIMULATOR_INITIALIZED")

    def next_candle(self):
        """
        Generates next synthetic candle.
        """

        self.current_time += timedelta(minutes=1)

        change = random.uniform(-self.volatility, self.volatility)

        open_price = self.current_price
        close_price = self.current_price + change

        high_price = max(open_price, close_price) + random.uniform(0, self.volatility)
        low_price = min(open_price, close_price) - random.uniform(0, self.volatility)

        candle = Candle(
            timestamp=self.current_time,
            open_price=open_price,
            high_price=high_price,
            low_price=low_price,
            close_price=close_price,
        )

        self.current_price = close_price

        log_event(f"PRICE_CANDLE | Close: {close_price:.4f}")

        return candle
