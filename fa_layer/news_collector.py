"""
SPIS FA Layer — News Collector (Production Safe)

Pulls crypto news from CryptoPanic API (Developer v2).
Applies 6-hour decay filter.
Deduplicates titles.
Fault-tolerant (never crashes system).
Detinistic and governance-safe.
"""

import os
import requests
from datetime import datetime, timezone, timedelta
from dotenv import load_dotenv


class NewsCollector:

    BASE_URL = "https://cryptopanic.com/api/developer/v2/posts/"

    def __init__(self):

        load_dotenv()

        self.api_key = os.getenv("CRYPTOPANIC_API_KEY")

        if not self.api_key:
            # DO NOT crash system — disable FA instead
            print("[FA WARNING] CRYPTOPANIC_API_KEY not found. FA disabled.")
            self.api_key = None

        self.decay_hours = 6

    def fetch_recent_news(self, limit=50):

        # If no API key → disable FA silently
        if not self.api_key:
            return []

        params = {
            "auth_token": self.api_key,
            "kind": "news"
        }

        try:
            response = requests.get(self.BASE_URL, params=params, timeout=10)

            # If rate limited or error → do NOT crash
            if response.status_code != 200:
                print(
                    f"[FA WARNING] CryptoPanic API error: "
                    f"{response.status_code}. FA skipped."
                )
                return []

            data = response.json()

        except requests.exceptions.RequestException as e:
            print(f"[FA WARNING] News request failed: {e}. FA skipped.")
            return []

        headlines = []

        now = datetime.now(timezone.utc)
        cutoff = now - timedelta(hours=self.decay_hours)

        seen_titles = set()

        for item in data.get("results", [])[:limit]:

            title = item.get("title", "").strip()
            published_at = item.get("published_at")

            if not title or not published_at:
                continue

            try:
                published_dt = datetime.fromisoformat(
                    published_at.replace("Z", "+00:00")
                )
            except Exception:
                continue

            # 6-hour decay
            if published_dt < cutoff:
                continue

            title_hash = hash(title.lower())
            if title_hash in seen_titles:
                continue

            seen_titles.add(title_hash)

            headlines.append({
                "title": title,
                "published_at": published_dt,
                "source": item.get("source", {}).get("title", "Unknown")
            })

        return headlines
