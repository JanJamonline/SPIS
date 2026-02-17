"""
SPIS FA Layer — Economic Calendar (Production Safe Version)

Parses ForexFactory XML calendar.
Detects HIGH impact events.
Checks ±2 hour window.

✅ Production Safe:
- Handles 429 rate limits
- Handles network failures
- Caches last successful result
- Never crashes Streamlit

Deterministic.
"""

import requests
import xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta


class EconomicCalendar:

    RSS_URL = "https://nfs.faireconomy.media/ff_calendar_thisweek.xml"

    def __init__(self):
        self.time_window_hours = 2  # ±2 hour window

        # Cache control
        self.cache_duration_minutes = 15
        self._last_fetch_time = None
        self._cached_result = {
            "macro_risk_active": False,
            "event_name": None,
            "hours_from_event": None
        }

    # ==========================================================
    # INTERNAL SAFE FETCH
    # ==========================================================

    def _fetch_calendar(self):

        try:
            response = requests.get(self.RSS_URL, timeout=10)

            # Handle rate limit
            if response.status_code == 429:
                return None

            response.raise_for_status()

            return response.content

        except Exception:
            return None

    # ==========================================================
    # MAIN CHECK
    # ==========================================================

    def check_macro_risk(self):

        now = datetime.now(timezone.utc)

        # Use cache if still valid
        if self._last_fetch_time:
            elapsed = (now - self._last_fetch_time).total_seconds() / 60
            if elapsed < self.cache_duration_minutes:
                return self._cached_result

        xml_content = self._fetch_calendar()

        # If fetch failed → return cached safe result
        if not xml_content:
            return self._cached_result

        try:
            root = ET.fromstring(xml_content)
        except Exception:
            return self._cached_result

        macro_result = {
            "macro_risk_active": False,
            "event_name": None,
            "hours_from_event": None
        }

        for event in root.findall("event"):

            impact = event.find("impact").text
            date_str = event.find("date").text
            time_str = event.find("time").text
            title = event.find("title").text

            if impact != "High":
                continue

            try:
                event_datetime = datetime.strptime(
                    date_str + " " + time_str,
                    "%a %b %d %Y %I:%M%p"
                )
                event_datetime = event_datetime.replace(tzinfo=timezone.utc)
            except Exception:
                continue

            time_diff = abs((event_datetime - now).total_seconds()) / 3600

            if time_diff <= self.time_window_hours:
                macro_result = {
                    "macro_risk_active": True,
                    "event_name": title,
                    "hours_from_event": round(time_diff, 2)
                }
                break

        # Update cache
        self._cached_result = macro_result
        self._last_fetch_time = now

        return macro_result
