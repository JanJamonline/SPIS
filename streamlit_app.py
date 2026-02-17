"""
SPIS v1.2.2 — Market Intelligence System
Institutional Stabilized UI
Core logic untouched.
No feature removed.
Enhanced trader readability.
+ Phase 12 Predictive Expansion Outlook
+ Guided Decision Banner
+ Capital Allocation Intelligence Panel
"""

import streamlit as st
import time
from datetime import datetime

from trader_layer.trader_engine import TraderEngine
from trader_layer.capital_allocation_engine import CapitalAllocationEngine
from monitoring_layer.decision_stability_monitor import DecisionStabilityMonitor
from monitoring_layer.telemetry_engine import TelemetryEngine
from price_module.price_manager import PriceManager


# ==========================================================
# Page Setup
# ==========================================================

st.set_page_config(
    page_title="SPIS v1.2.2 — Market Intelligence System",
    layout="wide"
)

REFRESH_SECONDS = 60


# ==========================================================
# Safe Auto Refresh
# ==========================================================

if "last_refresh" not in st.session_state:
    st.session_state.last_refresh = time.time()

if time.time() - st.session_state.last_refresh > REFRESH_SECONDS:
    st.session_state.last_refresh = time.time()
    st.rerun()


# ==========================================================
# View Mode Toggle
# ==========================================================

view_mode = st.radio(
    "View Mode",
    ["Professional", "Guided"],
    horizontal=True
)


# ==========================================================
# Initialize Systems
# ==========================================================

if "stability_monitor" not in st.session_state:
    st.session_state.stability_monitor = DecisionStabilityMonitor()

engine = TraderEngine(stability_monitor=st.session_state.stability_monitor)
telemetry_engine = TelemetryEngine()
pm = PriceManager()

result = engine.generate_trader_view()
telemetry = telemetry_engine.compute()


# ==========================================================
# HEADER
# ==========================================================

st.title("SPIS v1.2.2 — Market Intelligence System")
st.caption("Institutional Market Intelligence — Governed, Observable, Stable")

sol_price = pm.get_ohlc("SOL", "1h", 1)[-1]["close"]
btc_price = pm.get_ohlc("BTC", "1h", 1)[-1]["close"]

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("SOL Price", round(sol_price, 2))

with col2:
    st.metric("BTC Price", round(btc_price, 2))

with col3:
    st.metric("Market Bias", result["current_market_state"])

with col4:
    st.metric("Confidence", result["confidence"])

st.divider()


# ==========================================================
# 🎯 GUIDED DECISION BANNER
# ==========================================================

if view_mode == "Guided":

    primary_action = result["action_plan"]["primary_action"]
    confidence = result["confidence"]
    risk_level = result["trade_risk_level"]

    if "SHORT" in primary_action.upper():
        banner_text = "🔴 GO SHORT"
        banner_color = "#ff4b4b"
    elif "LONG" in primary_action.upper():
        banner_text = "🟢 GO LONG"
        banner_color = "#00cc66"
    else:
        banner_text = "🟡 WAIT"
        banner_color = "#ffcc00"

    st.markdown(
        f"""
        <div style="
            padding:30px;
            border-radius:14px;
            background-color:#111111;
            border:4px solid {banner_color};
            text-align:center;
            margin-bottom:25px;
        ">
            <h1 style="color:{banner_color}; margin-bottom:15px;">
                {banner_text}
            </h1>
            <h4 style="color:white;">
                Confidence: {confidence}%  |  Risk Level: {risk_level}
            </h4>
        </div>
        """,
        unsafe_allow_html=True
    )

st.divider()


# ==========================================================
# ACTION PLAN
# ==========================================================

st.subheader("Market Action Plan")

colA, colB, colC = st.columns(3)

with colA:
    st.metric("Primary Action", result["action_plan"]["primary_action"])

with colB:
    st.metric("Execution Style", result["action_plan"]["execution_style"])

with colC:
    st.metric("Aggression", result["action_plan"]["aggression"])

st.divider()


# ==========================================================
# MULTI-HORIZON OUTLOOK
# ==========================================================

st.subheader("Multi-Horizon Outlook")

cols = st.columns(4)
timeframes = ["1H", "6H", "12H", "24H"]

for i, tf in enumerate(timeframes):
    with cols[i]:
        st.metric(tf, result["outlook"][tf])

st.divider()


# ==========================================================
# TRADE PLANS
# ==========================================================

st.subheader("Trade Plans — Structured Execution View")

for tf in timeframes:

    plan = result["trade_plans"][tf]
    st.markdown(f"### {tf}")

    if "range_high" in plan:

        st.info(f"Range Mode: {round(plan['range_low'],2)} → {round(plan['range_high'],2)}")

        colL, colS = st.columns(2)

        with colL:
            st.markdown("**Long Setup (Range Low)**")
            st.write("Entry:", round(plan["long_plan"]["entry"], 4))
            st.write("Stop Loss:", round(plan["long_plan"]["stop_loss"], 4))
            st.write("TP1:", round(plan["long_plan"]["tp1"], 4))
            st.write("TP2:", round(plan["long_plan"]["tp2"], 4))

        with colS:
            st.markdown("**Short Setup (Range High)**")
            st.write("Entry:", round(plan["short_plan"]["entry"], 4))
            st.write("Stop Loss:", round(plan["short_plan"]["stop_loss"], 4))
            st.write("TP1:", round(plan["short_plan"]["tp1"], 4))
            st.write("TP2:", round(plan["short_plan"]["tp2"], 4))

    else:

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("Entry", round(plan["entry"], 4))

        with col2:
            st.metric("Stop Loss", round(plan["stop_loss"], 4))

        with col3:
            st.metric("TP1", round(plan["tp1"], 4))

        with col4:
            st.metric("TP2", round(plan["tp2"], 4))

    st.divider()


# ==========================================================
# 🔮 PREDICTIVE EXPANSION OUTLOOK
# ==========================================================

st.subheader("Predictive Expansion Outlook (5% Move Probability)")

predictive = result.get("predictive_outlook")

if predictive:

    colX1, colX2, colX3, colX4 = st.columns(4)

    with colX1:
        st.metric("Up 6H", f"{predictive.get('up_6h', 0)}%")

    with colX2:
        st.metric("Down 6H", f"{predictive.get('down_6h', 0)}%")

    with colX3:
        st.metric("Up 12H", f"{predictive.get('up_12h', 0)}%")

    with colX4:
        st.metric("Down 12H", f"{predictive.get('down_12h', 0)}%")

st.divider()


# ==========================================================
# 🧮 CAPITAL ALLOCATION INTELLIGENCE
# ==========================================================

st.subheader("Capital Allocation Intelligence (Manual Entry)")

colC1, colC2, colC3 = st.columns(3)

with colC1:
    total_capital = st.number_input("Total Capital", value=10000.0)

with colC2:
    intended_position_size = st.number_input("Position Size ($)", value=1000.0)

with colC3:
    leverage = st.number_input("Leverage", value=5.0)

colC4, colC5 = st.columns(2)

with colC4:
    entry_price = st.number_input("Entry Price", value=float(sol_price))

with colC5:
    stop_loss_price = st.number_input("Stop Loss Price", value=float(sol_price * 0.95))

allocation_engine = CapitalAllocationEngine(
    total_capital=total_capital,
    intended_position_size=intended_position_size,
    leverage=leverage,
    entry_price=entry_price,
    stop_loss_price=stop_loss_price
)

allocation_result = allocation_engine.analyze()

colR1, colR2, colR3 = st.columns(3)

with colR1:
    st.metric("Account Risk %", f"{allocation_result['account_risk_percent']}%")

with colR2:
    st.metric("Dollar Risk", f"${allocation_result['dollar_risk']}")

with colR3:
    st.metric("Ideal Position Size", f"${allocation_result['ideal_position_size']}")

risk_level = allocation_result["risk_level"]

if risk_level == "HIGH RISK":
    st.error("⚠ HIGH RISK — Reduce position size.")
elif risk_level == "MODERATE RISK":
    st.warning("Moderate Risk — Manage carefully.")
else:
    st.success("Risk within safe threshold.")

st.divider()


# ==========================================================
# TELEMETRY
# ==========================================================

st.subheader("System Telemetry — Operational Monitoring")

colT1, colT2, colT3, colT4 = st.columns(4)

with colT1:
    st.metric("Rolling Risk Avg", telemetry["rolling_risk_avg"])

with colT2:
    st.metric("Risk Trend", telemetry["risk_trend"])

with colT3:
    st.metric("Flip Rate", telemetry["flip_rate"])

with colT4:
    st.metric("Escalation Rate", telemetry["escalation_rate"])

st.metric("System Health Score", telemetry["system_health_score"])
st.success(f"Health Grade: {telemetry['health_grade']}")

st.caption(f"Last Updated: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')} UTC")
