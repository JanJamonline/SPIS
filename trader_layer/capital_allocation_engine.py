"""
SPIS Capital Allocation Intelligence Engine
Phase 14 – Manual Capital & Leverage Risk Control

Purpose:
- User manually inputs:
    • Total capital
    • Intended position size
    • Leverage
    • Entry
    • Stop loss

- Engine computes:
    • Dollar risk
    • % account risk
    • Liquidation proximity risk
    • Ideal position size (based on 3% rule)
    • Risk classification

This engine:
- Does NOT execute trades
- Does NOT modify trade plans
- Does NOT override TraderEngine

Pure advisory discipline layer.
"""


class CapitalAllocationEngine:

    def __init__(
        self,
        total_capital,
        intended_position_size,
        leverage,
        entry_price,
        stop_loss_price,
        risk_per_trade_percent=3.0
    ):

        self.total_capital = float(total_capital)
        self.intended_position_size = float(intended_position_size)
        self.leverage = float(leverage)
        self.entry_price = float(entry_price)
        self.stop_loss_price = float(stop_loss_price)
        self.risk_per_trade_percent = float(risk_per_trade_percent)

    # ==========================================================
    # 🔹 Core Risk Calculation
    # ==========================================================

    def _calculate_price_risk_percent(self):

        if self.entry_price == 0:
            return 0.0

        return abs(self.entry_price - self.stop_loss_price) / self.entry_price

    def _calculate_dollar_risk(self):

        price_risk_pct = self._calculate_price_risk_percent()

        notional_value = self.intended_position_size * self.leverage

        return notional_value * price_risk_pct

    def _calculate_account_risk_percent(self):

        dollar_risk = self._calculate_dollar_risk()

        if self.total_capital == 0:
            return 0.0

        return (dollar_risk / self.total_capital) * 100

    # ==========================================================
    # 🔹 Ideal Position Size (Based on 3% Rule)
    # ==========================================================

    def _calculate_ideal_position_size(self):

        max_allowed_risk_dollars = (
            self.total_capital * (self.risk_per_trade_percent / 100)
        )

        price_risk_pct = self._calculate_price_risk_percent()

        if price_risk_pct == 0 or self.leverage == 0:
            return 0.0

        ideal_position = max_allowed_risk_dollars / (
            price_risk_pct * self.leverage
        )

        return ideal_position

    # ==========================================================
    # 🔹 Risk Classification
    # ==========================================================

    def _classify_risk(self, account_risk_pct):

        if account_risk_pct <= self.risk_per_trade_percent:
            return "SAFE"

        if account_risk_pct <= self.risk_per_trade_percent * 1.5:
            return "MODERATE RISK"

        if account_risk_pct <= self.risk_per_trade_percent * 2:
            return "HIGH RISK"

        return "EXTREME RISK"

    # ==========================================================
    # 🔹 Public Interface
    # ==========================================================

    def analyze(self):

        price_risk_pct = self._calculate_price_risk_percent()
        dollar_risk = self._calculate_dollar_risk()
        account_risk_pct = self._calculate_account_risk_percent()
        ideal_position = self._calculate_ideal_position_size()
        risk_level = self._classify_risk(account_risk_pct)

        return {
            "price_risk_percent": round(price_risk_pct * 100, 4),
            "dollar_risk": round(dollar_risk, 2),
            "account_risk_percent": round(account_risk_pct, 2),
            "ideal_position_size": round(ideal_position, 4),
            "risk_level": risk_level,
            "max_allowed_risk_percent": self.risk_per_trade_percent
        }
