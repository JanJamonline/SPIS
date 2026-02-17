"""
SPIS FA Layer — Deterministic News Classifier

Classifies headlines into:
- HIGH_RISK
- BULLISH_SUPPORT
- BEARISH_SUPPORT
- NEUTRAL

Assigns severity levels (1–3).
No randomness.
No ML.
Fully deterministic.
"""

class NewsClassifier:

    def __init__(self):

        # Major systemic risk keywords (severity 3)
        self.high_risk_keywords = [
            "war",
            "invasion",
            "attack",
            "sanction",
            "collapse",
            "default",
            "hack",
            "exploit",
            "outage",
            "lawsuit",
            "ban",
            "crisis",
            "emergency",
        ]

        # Bullish macro/crypto support keywords
        self.bullish_keywords = [
            "etf approved",
            "rate cut",
            "stimulus",
            "partnership",
            "adoption",
            "upgrade successful",
            "network upgrade",
            "institutional inflow",
            "approval",
            "expansion",
        ]

        # Bearish macro/crypto support keywords
        self.bearish_keywords = [
            "rate hike",
            "crackdown",
            "regulation",
            "lawsuit",
            "investigation",
            "recession",
            "cpi higher",
            "inflation surge",
            "downgrade",
            "liquidation",
        ]

    def classify(self, headlines):

        classified = []

        for item in headlines:

            title = item["title"].lower()

            category = "NEUTRAL"
            severity = 1
            direction = 0

            # HIGH RISK
            for keyword in self.high_risk_keywords:
                if keyword in title:
                    category = "HIGH_RISK"
                    severity = 3
                    direction = 0
                    break

            # BULLISH
            if category == "NEUTRAL":
                for keyword in self.bullish_keywords:
                    if keyword in title:
                        category = "BULLISH_SUPPORT"
                        severity = 2
                        direction = 1
                        break

            # BEARISH
            if category == "NEUTRAL":
                for keyword in self.bearish_keywords:
                    if keyword in title:
                        category = "BEARISH_SUPPORT"
                        severity = 2
                        direction = -1
                        break

            classified.append({
                "title": item["title"],
                "published_at": item["published_at"],
                "source": item["source"],
                "category": category,
                "severity": severity,
                "direction": direction
            })

        return classified
