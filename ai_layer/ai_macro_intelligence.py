"""
SPIS AI Macro Intelligence Layer (Hybrid Model)

Primary: OpenAI-based narrative classification
Fallback: Deterministic local escalation scoring

Rules:
- Never outputs LONG/SHORT
- Never overrides TA
- Only outputs structured macro intelligence
- AI influence capped in MacroRiskEngine
- Fails gracefully
"""

import os
from datetime import datetime
from dotenv import load_dotenv

# Optional OpenAI import (safe fallback if not installed)
try:
    from openai import OpenAI
except Exception:
    OpenAI = None


class AIMacroIntelligence:

    def __init__(self):

        load_dotenv()

        self.openai_key = os.getenv("OPENAI_API_KEY")

        if self.openai_key and OpenAI:
            try:
                self.client = OpenAI(api_key=self.openai_key)
                self.openai_available = True
            except Exception:
                self.client = None
                self.openai_available = False
        else:
            self.client = None
            self.openai_available = False

    # ---------------------------------------------------------
    # Public Interface
    # ---------------------------------------------------------

    def analyze(self, headlines):

        if not headlines:
            return self._safe_response("No recent headlines", 0.0, "none")

        # Try OpenAI first
        if self.openai_available:
            try:
                return self._analyze_with_openai(headlines)
            except Exception:
                pass  # fallback automatically

        # Fallback deterministic method
        return self._fallback_analysis(headlines)

    # ---------------------------------------------------------
    # OpenAI Analysis
    # ---------------------------------------------------------

    def _analyze_with_openai(self, headlines):

        combined_text = "\n".join(
            [item["title"] for item in headlines[:15]]
        )

        prompt = f"""
        Analyze the following crypto and macro news headlines.

        Determine:
        1. Dominant macro narrative
        2. Escalation severity from 0 to 1
        3. Risk level: NORMAL, ELEVATED, HIGH, CRISIS

        Headlines:
        {combined_text}

        Return JSON:
        {{
            "macro_narrative": "...",
            "risk_level": "...",
            "escalation_score": 0.0-1.0
        }}
        """

        response = self.client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            temperature=0
        )

        content = response.choices[0].message.content

        # Attempt to parse JSON safely
        try:
            import json
            parsed = json.loads(content)
        except Exception:
            return self._fallback_analysis(headlines)

        escalation = float(parsed.get("escalation_score", 0.0))
        escalation = max(0.0, min(1.0, escalation))

        return {
            "macro_narrative": parsed.get("macro_narrative", "AI Analysis"),
            "risk_level": parsed.get("risk_level", "NORMAL"),
            "escalation_score": escalation,
            "ai_source": "openai"
        }

    # ---------------------------------------------------------
    # Fallback Deterministic Analysis
    # ---------------------------------------------------------

    def _fallback_analysis(self, headlines):

        risk_keywords = [
            "war", "sanction", "ban", "collapse",
            "lawsuit", "attack", "default",
            "crisis", "emergency", "liquidation"
        ]

        escalation_count = 0

        for item in headlines:
            title = item["title"].lower()
            for word in risk_keywords:
                if word in title:
                    escalation_count += 1

        escalation_score = min(escalation_count * 0.15, 1.0)

        if escalation_score < 0.3:
            risk_level = "NORMAL"
        elif escalation_score < 0.55:
            risk_level = "ELEVATED"
        elif escalation_score < 0.8:
            risk_level = "HIGH"
        else:
            risk_level = "CRISIS"

        return {
            "macro_narrative": "Deterministic Fallback",
            "risk_level": risk_level,
            "escalation_score": escalation_score,
            "ai_source": "fallback"
        }

    # ---------------------------------------------------------
    # Safe Response
    # ---------------------------------------------------------

    def _safe_response(self, narrative, escalation, source):

        return {
            "macro_narrative": narrative,
            "risk_level": "NORMAL",
            "escalation_score": escalation,
            "ai_source": source
        }
