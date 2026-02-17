"""
SPIS YFinance Price Source

Provides SOL price data using Yahoo Finance.
Supports:
- Latest price
- Rolling OHLC
- Historical date-range OHLC
"""

import yfinance as yf
from datetime import datetime
from data_sources.base_source import BasePriceSource


class YFinanceSource(BasePriceSource):
    """
    Yahoo Finance implementation of BasePriceSource.
    """

    def __init__(self):
        self.symbol_map = {
            "SOL": "SOL-USD"
        }

    def get_latest_price(self, symbol: str):
        ticker_symbol = self.symbol_map.get(symbol)

        if not ticker_symbol:
            raise ValueError(f"Unsupported symbol: {symbol}")

        ticker = yf.Ticker(ticker_symbol)
        data = ticker.history(period="1d", interval="1m")

        if data.empty:
            raise ValueError("No data returned from yfinance.")

        latest_close = float(data["Close"].iloc[-1])
        return latest_close

    def get_ohlc(self, symbol: str, interval: str, limit: int):
        """
        Rolling OHLC (recent candles)
        """
        return self._fetch_ohlc(symbol, interval, period="60d", limit=limit)

    def get_historical_ohlc(self, symbol: str, interval: str, start: str, end: str):
        """
        Historical OHLC by date range.

        start/end format: "YYYY-MM-DD"
        """
        return self._fetch_ohlc(symbol, interval, start=start, end=end)

    def _fetch_ohlc(self, symbol: str, interval: str, period=None, limit=None, start=None, end=None):
        ticker_symbol = self.symbol_map.get(symbol)

        if not ticker_symbol:
            raise ValueError(f"Unsupported symbol: {symbol}")

        ticker = yf.Ticker(ticker_symbol)

        interval_map = {
            "1h": "60m",
            "4h": "60m",
        }

        yf_interval = interval_map.get(interval)

        if not yf_interval:
            raise ValueError(f"Unsupported interval: {interval}")

        if start and end:
            data = ticker.history(start=start, end=end, interval=yf_interval)
        else:
            data = ticker.history(period=period, interval=yf_interval)

        if data.empty:
            raise ValueError("No historical data returned from yfinance.")

        if limit:
            multiplier = 4 if interval == "4h" else 1
            required = limit * multiplier
            data = data.tail(required)

        candles = []

        if interval == "1h":
            for index, row in data.iterrows():
                candles.append({
                    "timestamp": index.to_pydatetime(),
                    "open": float(row["Open"]),
                    "high": float(row["High"]),
                    "low": float(row["Low"]),
                    "close": float(row["Close"]),
                })

        elif interval == "4h":
            rows = list(data.iterrows())

            for i in range(0, len(rows), 4):
                chunk = rows[i:i+4]
                if len(chunk) < 4:
                    continue

                timestamps = [c[0] for c in chunk]
                opens = [float(c[1]["Open"]) for c in chunk]
                highs = [float(c[1]["High"]) for c in chunk]
                lows = [float(c[1]["Low"]) for c in chunk]
                closes = [float(c[1]["Close"]) for c in chunk]

                candles.append({
                    "timestamp": timestamps[0].to_pydatetime(),
                    "open": opens[0],
                    "high": max(highs),
                    "low": min(lows),
                    "close": closes[-1],
                })

        return candles
