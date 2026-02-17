"""
SPIS Macro Risk Engine – Hybrid Model (Phase 4 + AI Enhancement)

Combines:
- NewsCollector
- NewsClassifier
- FAAggregator
- EconomicCalendar
- AIMacroIntelligence (Hybrid AI Layer)

Produces macro environment classification.

Rules:
- Does NOT override TA direction
- Only influences execution aggressiveness
- 30-minute cache
- Time-decay applied
- Graceful degradation
- AI influence capped and additive only
"""

from datetime import datetime, timezone

from fa_layer.news_collector import NewsCollector
from fa_layer.news_classifier import NewsClassifier
from fa_layer.fa_aggregator import FAAggregator
from fa_layer.economic_calendar import EconomicCalendar
from ai_layer.ai_macro_intelligence import AIMacroIntelligence


class MacroRiskEngine:

    def __init__(self):

        self.cache_duration_minutes = 30
        self._last_update = None
        self._cached_result = None

        self.news_collector = NewsCollector()
        self.news_classifier = NewsClassifier()
        self.fa_aggregator = FAAggregator()
        self.calendar = EconomicCalendar()

        # NEW: AI Macro Intelligence Layer
        self.ai_macro = AIMacroIntelligence()

    # ---------------------------------------------------------
    # Public Interface
    # ---------------------------------------------------------

    def evaluate_macro_risk(self):

        now = datetime.now(timezone.utc)

        # Use cache if valid
        if self._last_update:
            elapsed = (now - self._last_update).total_seconds() / 60
            if elapsed < self.cache_duration_minutes:
                return self._cached_result

        try:
            headlines = self.news_collector.fetch_recent_news()
            classified = self.news_classifier.classify(headlines)

            # Count risk & directional strength
            high_risk_count = 0
            directional_severity = 0

            for item in classified:
                if item["category"] == "HIGH_RISK":
                    high_risk_count += 1
                else:
                    directional_severity += item["severity"]

            # Economic calendar check
            calendar_risk = self.calendar.check_macro_risk()

            macro_risk_score = 0.0

            # ---------------------------------------------
            # Deterministic Risk Scoring (UNCHANGED)
            # ---------------------------------------------

            # High risk headlines weight
            macro_risk_score += min(high_risk_count * 0.15, 0.6)

            # Directional news adds mild volatility risk
            macro_risk_score += min(directional_severity * 0.05, 0.2)

            # Economic event weight
            if calendar_risk.get("macro_risk_active"):
                macro_risk_score += 0.25

            # ---------------------------------------------
            # AI Macro Intelligence (ADDITIVE ONLY)
            # ---------------------------------------------

            ai_result = self.ai_macro.analyze(headlines)

            ai_escalation_score = ai_result.get("escalation_score", 0.0)

            # AI risk weight capped at 0.25
            ai_weight = min(ai_escalation_score * 0.25, 0.25)

            macro_risk_score += ai_weight

            # ---------------------------------------------
            # Cap
            # ---------------------------------------------

            macro_risk_score = min(1.0, macro_risk_score)

            # ---------------------------------------------
            # Classify regime (UNCHANGED THRESHOLDS)
            # ---------------------------------------------

            if macro_risk_score < 0.30:
                macro_state = "NORMAL"
            elif macro_risk_score < 0.55:
                macro_state = "ELEVATED"
            elif macro_risk_score < 0.80:
                macro_state = "HIGH"
            else:
                macro_state = "CRISIS"

            result = {
                "macro_available": True,
                "macro_state": macro_state,
                "macro_risk_score": round(macro_risk_score, 4),
                "ai_macro_narrative": ai_result.get("macro_narrative"),
                "ai_source": ai_result.get("ai_source"),
                "last_updated": now.isoformat()
            }

        except Exception:
            # Graceful fallback
            result = {
                "macro_available": False,
                "macro_state": "UNAVAILABLE",
                "macro_risk_score": 0.0,
                "ai_macro_narrative": None,
                "ai_source": "none",
                "last_updated": now.isoformat()
            }

        # Cache result
        self._cached_result = result
        self._last_update = now

        return result
