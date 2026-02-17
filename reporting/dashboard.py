"""
SPIS Dashboard Report Layer (v1)

Presentation-only layer.
Does NOT modify intelligence.
Does NOT alter scoring.
Pure formatting.

Outputs clean structured console report.
"""

from datetime import datetime


class SPISDashboard:

    VERSION = "SPIS v1.0"

    @staticmethod
    def render(result: dict):

        now = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")

        print("\n" + "=" * 60)
        print(f"{SPISDashboard.VERSION} INTELLIGENCE REPORT")
        print("=" * 60)

        print(f"Timestamp:           {now}")
        print(f"Symbol:              {result['symbol']}")
        print("-" * 60)

        # ----------------------------
        # REGIME & HORIZON
        # ----------------------------
        print("MARKET STRUCTURE")
        print(f"Regime (v2):         {result.get('regime_v2')}")
        print(f"Selected Horizon:    {result.get('selected_horizon')}")
        print("-" * 60)

        # ----------------------------
        # TA SECTION
        # ----------------------------
        print("TECHNICAL ANALYSIS")
        print(f"TA Direction:        {result.get('ta_bias')}")
        print(f"Raw TA Score:        {result.get('ta_score')}")
        print(f"Calibrated Prob.:    {result.get('calibrated_confidence')}%")
        print("-" * 60)

        # ----------------------------
        # FA SECTION
        # ----------------------------
        print("FUNDAMENTAL ANALYSIS")
        print(f"FA Headlines Used:   {result.get('fa_headline_count')}")
        print(f"FA Adjustment:       {result.get('fa_adjustment')}")
        print("-" * 60)

        # ----------------------------
        # MACRO RISK
        # ----------------------------
        print("MACRO RISK")
        print(f"Macro Risk Active:   {result.get('macro_risk_active')}")
        print(f"Macro Event:         {result.get('macro_event')}")
        print("-" * 60)

        # ----------------------------
        # FINAL OUTPUT
        # ----------------------------
        print("FINAL INTELLIGENCE OUTPUT")
        print(f"Final Direction:     {result.get('final_bias')}")
        print(f"Final Score:         {result.get('final_score')}")
        print(f"Confidence Cap:      {result.get('confidence_cap')}")
        print(f"Risk Flag:           {result.get('risk_flag')}")
        print("=" * 60 + "\n")
