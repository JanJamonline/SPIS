"""
SPIS Binance Data Source

Secondary price source (failover).
Uses Binance public REST API.

Extended:
- Historical date-range support (paginated)
- Volume included
- Deterministic UTC timestamps
"""

import requests
from datetime import datetime, timezone
import time


class BinanceSource:

    BASE_URL = "https://api.binance.com/api/v3"

    def __init__(self):
        pass

    # ==========================================================
    # 🔹 Latest Price
    # ==========================================================

    def get_latest_price(self, symbol: str):

        symbol_pair = f"{symbol}USDT"

        url = f"{self.BASE_URL}/ticker/price"
        params = {"symbol": symbol_pair}

        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()

        data = response.json()

        return float(data["price"])

    # ==========================================================
    # 🔹 Recent OHLC (Limit-Based)
    # ==========================================================

    def get_ohlc(self, symbol: str, timeframe: str, limit: int):

        symbol_pair = f"{symbol}USDT"

        interval_map = {
            "1h": "1h",
            "4h": "4h"
        }

        if timeframe not in interval_map:
            raise ValueError("Unsupported timeframe for Binance.")

        url = f"{self.BASE_URL}/klines"

        params = {
            "symbol": symbol_pair,
            "interval": interval_map[timeframe],
            "limit": limit
        }

        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()

        data = response.json()

        candles = []

        for k in data:
            candles.append({
                "timestamp": datetime.fromtimestamp(k[0] / 1000, tz=timezone.utc),
                "open": float(k[1]),
                "high": float(k[2]),
                "low": float(k[3]),
                "close": float(k[4]),
                "volume": float(k[5])
            })

        return candles

    # ==========================================================
    # 🔹 Historical Date Range (Paginated)
    # ==========================================================

    def get_historical_ohlc(
        self,
        symbol: str,
        timeframe: str,
        start_date: str,
        end_date: str
    ):
        """
        Pulls full historical OHLC between two dates using pagination.
        No artificial day limits.
        """

        symbol_pair = f"{symbol}USDT"

        interval_map = {
            "1h": "1h",
            "4h": "4h"
        }

        if timeframe not in interval_map:
            raise ValueError("Unsupported timeframe for Binance.")

        interval = interval_map[timeframe]

        start_ts = int(
            datetime.strptime(start_date, "%Y-%m-%d")
            .replace(tzinfo=timezone.utc)
            .timestamp() * 1000
        )

        end_ts = int(
            datetime.strptime(end_date, "%Y-%m-%d")
            .replace(tzinfo=timezone.utc)
            .timestamp() * 1000
        )

        url = f"{self.BASE_URL}/klines"

        all_candles = []
        current_start = start_ts

        while current_start < end_ts:

            params = {
                "symbol": symbol_pair,
                "interval": interval,
                "startTime": current_start,
                "endTime": end_ts,
                "limit": 1000
            }

            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()

            data = response.json()

            if not data:
                break

            for k in data:
                candle = {
                    "timestamp": datetime.fromtimestamp(
                        k[0] / 1000,
                        tz=timezone.utc
                    ),
                    "open": float(k[1]),
                    "high": float(k[2]),
                    "low": float(k[3]),
                    "close": float(k[4]),
                    "volume": float(k[5])
                }
                all_candles.append(candle)

            last_open_time = data[-1][0]

            # Advance start time to avoid duplicate candle
            current_start = last_open_time + 1

            # Respect API limits
            time.sleep(0.2)

        return all_candles
