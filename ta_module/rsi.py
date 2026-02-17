"""
SPIS RSI Momentum Module

Implements:
- RSI (default period 14)
- Momentum state classification
"""

import pandas as pd


class RSICalculator:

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

    def calculate_rsi(self, period: int = 14):
        """
        Returns pandas Series of RSI values.
        """
        delta = self.df["close"].diff()

        gain = delta.clip(lower=0)
        loss = -delta.clip(upper=0)

        avg_gain = gain.rolling(window=period).mean()
        avg_loss = loss.rolling(window=period).mean()

        rs = avg_gain / avg_loss

        rsi = 100 - (100 / (1 + rs))

        return rsi

    def get_latest_rsi(self, period: int = 14):
        rsi_series = self.calculate_rsi(period)

        if rsi_series.isna().all():
            raise ValueError("Not enough data for RSI calculation.")

        return float(rsi_series.iloc[-1])

    def analyze_momentum(self):
        """
        Returns dictionary:
            - rsi_value
            - momentum_state
        """
        rsi_value = self.get_latest_rsi()

        if rsi_value > 55:
            momentum_state = "BULLISH_MOMENTUM"
        elif rsi_value < 45:
            momentum_state = "BEARISH_MOMENTUM"
        else:
            momentum_state = "NEUTRAL"

        return {
            "rsi": rsi_value,
            "momentum_state": momentum_state
        }
