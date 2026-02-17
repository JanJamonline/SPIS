"""
SPIS v1.0 — Streamlit Dashboard (Production Version)

- Clean trader interface
- Auto refresh every 60 seconds
- Live SOL & BTC prices
- True multi-timeframe display
- Does NOT modify engine logic
- Safe for VPS systemd deployment
"""

import os
import sys

# ==========================================================
# FIX PYTHON PATH (CRITICAL FOR VPS)
# ==========================================================

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(CURRENT_DIR, ".."))

if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

# ==========================================================
# IMPORTS
# ==========================================================

import streamlit as st
from datetime import datetime, timezone
from streamlit_autorefresh import st_autorefresh

from trader_layer.trader_engine import TraderEngine
from price_module.price_manager import PriceManager

# ==========================================================
# PAGE CONFIG
# ==========================================================

st.set_page_config(
    page_title="SPIS v1.0",
    page_icon="📊",
    layout="wide"
)

# ==========================================================
# AUTO REFRESH (60 seconds)
# ==========================================================

st_autorefresh(interval=60 * 1000, key="spis_auto_refresh")

# ==========================================================
# HEADER
# ==========================================================

st.title("📊 SPIS v1.0 — Smart Predictive Intelligence System")
st.markdown("---")

# ==========================================================
# LIVE PRICE SECTION
# ==========================================================

pm = PriceManager()

try:
    sol_price = pm.get_ohlc("SOL", "1h", 1)[-1]["close"]
except Exception:
    sol_price = "N/A"

try:
    btc_price = pm.get_ohlc("BTC", "1h", 1)[-1]["close"]
except Exception:
    btc_price = "N/A"

col1, col2 = st.columns(2)

with col1:
    st.metric("SOL Price", f"${sol_price}")

with col2:
    st.metric("BTC Price", f"${btc_price}")

st.markdown("---")

# ==========================================================
# RUN TRADER ENGINE
# ==========================================================

engine = TraderEngine()
result = engine.generate_trader_view()

symbol = result["symbol"]
market_state = result["current_market_state"]
regime = result["regime"]
confidence = result["confidence"]
macro_risk = result["macro_risk"]
outlook = result["outlook"]
trade_plans = result["trade_plans"]

# ==========================================================
# MARKET OVERVIEW
# ==========================================================

st.subheader("🧠 Market Overview")

colA, colB, colC = st.columns(3)

with colA:
    st.metric("Current Market State", market_state)

with colB:
    st.metric("Regime", regime)

with colC:
    st.metric("Confidence", f"{confidence}%")

st.markdown("---")

# ==========================================================
# MULTI-TIMEFRAME TABLE
# ==========================================================

st.subheader("⏳ Multi-Timeframe Outlook")

table_data = {
    "Timeframe": [],
    "Bias": [],
    "Entry": [],
    "Stop Loss": [],
    "TP1": [],
    "TP2": []
}

for tf in ["1H", "6H", "12H", "24H"]:

    plan = trade_plans.get(tf, {})
    bias = outlook.get(tf, "N/A")

    entry = None
    sl = None
    tp1 = None
    tp2 = None

    # Range mode (dual plan)
    if "long_plan" in plan:
        entry = plan["long_plan"]["entry"]
        sl = plan["long_plan"]["stop_loss"]
        tp1 = plan["long_plan"]["tp1"]
        tp2 = plan["long_plan"]["tp2"]

    # Trend mode (single directional)
    elif "entry" in plan:
        entry = plan.get("entry")
        sl = plan.get("stop_loss")
        tp1 = plan.get("tp1")
        tp2 = plan.get("tp2")

    table_data["Timeframe"].append(tf)
    table_data["Bias"].append(bias)
    table_data["Entry"].append(entry)
    table_data["Stop Loss"].append(sl)
    table_data["TP1"].append(tp1)
    table_data["TP2"].append(tp2)

st.dataframe(table_data, use_container_width=True)

st.markdown("---")

# ==========================================================
# MACRO RISK SECTION
# ==========================================================

st.subheader("⚠ Macro Risk")

if macro_risk:
    st.error("High impact macro event active")
else:
    st.success("No macro risk detected")

st.markdown("---")

# ==========================================================
# FOOTER
# ==========================================================

st.caption(
    f"Last Updated: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S')} UTC"
)
