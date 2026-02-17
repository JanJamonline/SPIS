"""
SPIS Moving Average Module

Supports:
- 20 MA
- 200 MA
- MA relationship analysis
"""

import pandas as pd


class MovingAverageCalculator:

    def __init__(self, candles: list):
        """
        candles: list of dictionaries with keys:
            - timestamp
            - open
            - high
            - low
            - close
        """
        if not candles:
            raise ValueError("No candle data provided.")

        self.df = pd.DataFrame(candles)

        if "close" not in self.df.columns:
            raise ValueError("Candles must contain 'close' field.")

    def calculate_ma(self, period: int):
        """
        Returns pandas Series of moving average.
        """
        return self.df["close"].rolling(window=period).mean()

    def get_latest_ma(self, period: int):
        """
        Returns latest MA value.
        """
        ma_series = self.calculate_ma(period)

        if ma_series.isna().all():
            raise ValueError(f"Not enough data for MA{period}")

        return float(ma_series.iloc[-1])

    def analyze_ma_relationship(self):
        """
        Returns dictionary describing MA state:
            - ma20
            - ma200
            - relationship
        """
        ma20 = self.get_latest_ma(20)
        ma200 = self.get_latest_ma(200)

        if ma20 > ma200:
            relationship = "BULLISH"
        elif ma20 < ma200:
            relationship = "BEARISH"
        else:
            relationship = "NEUTRAL"

        return {
            "ma20": ma20,
            "ma200": ma200,
            "relationship": relationship
        }
