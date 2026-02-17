"""
SPIS Price Manager

Handles:
- Multi-source live OHLC
- Date-range historical (YFinance only)
- In-memory caching
- Automatic fallback to last valid dataset
- Deterministic behavior

No logic removed.
Architecture preserved.
"""

import time
from copy import deepcopy

from data_sources.yfinance_source import YFinanceSource
from data_sources.binance_source import BinanceSource
from governance.audit_log import log_event


class PriceManager:

    def __init__(self):

        self.primary = YFinanceSource()
        self.secondary = BinanceSource()

        # --------------------------------------------------
        # In-Memory Cache
        # --------------------------------------------------

        self.cache = {}  # key -> candles
        self.cache_ttl_seconds = 60  # reuse recent live data

        log_event(
            "PRICE_MANAGER_INITIALIZED | "
            "Primary: YFinance | Secondary: Binance"
        )

    # =====================================================
    # 🔹 INTERNAL: CACHE KEY
    # =====================================================

    def _cache_key(self, symbol, timeframe, limit):
        return f"{symbol}_{timeframe}_{limit}"

    # =====================================================
    # 🔹 INTERNAL: SAVE CACHE
    # =====================================================

    def _save_cache(self, key, candles):

        self.cache[key] = {
            "timestamp": time.time(),
            "data": deepcopy(candles)
        }

    # =====================================================
    # 🔹 INTERNAL: LOAD CACHE
    # =====================================================

    def _load_cache(self, key):

        if key not in self.cache:
            return None

        cached = self.cache[key]
        age = time.time() - cached["timestamp"]

        if age <= self.cache_ttl_seconds:
            log_event(f"CACHE_USED | Key: {key}")
            return deepcopy(cached["data"])

        return None

    # =====================================================
    # 🔹 RECENT OHLC (Multi-Source + Cache + Safe Fallback)
    # =====================================================

    def get_ohlc(self, symbol, timeframe, limit):

        key = self._cache_key(symbol, timeframe, limit)

        # --------------------------------------------------
        # 1️⃣ Check Cache First
        # --------------------------------------------------

        cached = self._load_cache(key)
        if cached:
            return cached

        # --------------------------------------------------
        # 2️⃣ Try Primary Source (YFinance)
        # --------------------------------------------------

        try:

            candles = self.primary.get_ohlc(symbol, timeframe, limit)

            if candles and len(candles) > 0:

                log_event(
                    f"PRICE_SOURCE_USED | Source: YFinance | "
                    f"Symbol: {symbol} | Timeframe: {timeframe}"
                )

                self._save_cache(key, candles)
                return candles

        except Exception as e:

            log_event(
                f"PRIMARY_SOURCE_FAILED | Error: {str(e)}"
            )

        # --------------------------------------------------
        # 3️⃣ Try Secondary Source (Binance)
        # --------------------------------------------------

        try:

            candles = self.secondary.get_ohlc(symbol, timeframe, limit)

            if candles and len(candles) > 0:

                log_event(
                    f"PRICE_SOURCE_USED | Source: Binance | "
                    f"Symbol: {symbol} | Timeframe: {timeframe}"
                )

                self._save_cache(key, candles)
                return candles

        except Exception as e:

            log_event(
                f"SECONDARY_SOURCE_FAILED | Error: {str(e)}"
            )

        # --------------------------------------------------
        # 4️⃣ Final Fallback: Use Last Known Cache (Even Expired)
        # --------------------------------------------------

        if key in self.cache:

            log_event(
                f"FALLBACK_TO_STALE_CACHE | "
                f"Symbol: {symbol} | Timeframe: {timeframe}"
            )

            return deepcopy(self.cache[key]["data"])

        # --------------------------------------------------
        # 5️⃣ If Nothing Works → Controlled Failure
        # --------------------------------------------------

        raise Exception(
            f"PRICE_RETRIEVAL_FAILED | "
            f"Symbol: {symbol} | Timeframe: {timeframe}"
        )

    # =====================================================
    # 🔹 HISTORICAL DATE RANGE (YFinance Only)
    # =====================================================

    def get_historical(self, symbol, timeframe, start_date, end_date):

        try:

            candles = self.primary.get_historical_ohlc(
                symbol,
                timeframe,
                start_date,
                end_date
            )

            log_event(
                f"PRICE_MANAGER_HISTORICAL | "
                f"Symbol: {symbol} | "
                f"Timeframe: {timeframe} | "
                f"Start: {start_date} | End: {end_date} | "
                f"Count: {len(candles)}"
            )

            return candles

        except Exception as e:

            log_event(
                f"HISTORICAL_RETRIEVAL_FAILED | Error: {str(e)}"
            )

            raise Exception(
                "Historical date-range retrieval failed via YFinance."
            )
