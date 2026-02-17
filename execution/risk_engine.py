"""
SPIS Fixed Percentage Risk Engine

Enforces:
- Max risk per trade
- Max total portfolio exposure
- Capital protection
"""

from governance.audit_log import log_event


class RiskEngineError(Exception):
    pass


class FixedRiskEngine:
    def __init__(
        self,
        total_capital: float,
        max_risk_per_trade_pct: float = 0.02,
        max_total_exposure_pct: float = 0.20,
    ):
        if total_capital <= 0:
            raise RiskEngineError("Total capital must be positive.")

        if not (0 < max_risk_per_trade_pct <= 1):
            raise RiskEngineError("Invalid max risk per trade percentage.")

        if not (0 < max_total_exposure_pct <= 1):
            raise RiskEngineError("Invalid max total exposure percentage.")

        self.total_capital = total_capital
        self.max_risk_per_trade_pct = max_risk_per_trade_pct
        self.max_total_exposure_pct = max_total_exposure_pct

        self.current_exposure = 0.0

        log_event(
            f"RISK_ENGINE_INITIALIZED | Capital: {total_capital} | "
            f"MaxRiskPerTrade: {max_risk_per_trade_pct} | "
            f"MaxExposure: {max_total_exposure_pct}"
        )

    def calculate_position_size(self):
        """
        Calculates maximum allowable position size based on per-trade risk.
        """

        return self.total_capital * self.max_risk_per_trade_pct

    def can_open_position(self):
        """
        Checks whether new position can be opened
        based on total exposure constraint.
        """

        max_exposure_amount = self.total_capital * self.max_total_exposure_pct

        if self.current_exposure >= max_exposure_amount:
            log_event("RISK_BLOCK | Max total exposure reached.")
            return False

        return True

    def open_position(self, position_size: float):
        """
        Attempts to open a position.
        """

        if position_size <= 0:
            raise RiskEngineError("Position size must be positive.")

        max_position_size = self.calculate_position_size()

        if position_size > max_position_size:
            log_event("RISK_BLOCK | Position size exceeds per-trade risk limit.")
            return False

        if not self.can_open_position():
            return False

        self.current_exposure += position_size

        log_event(
            f"RISK_POSITION_OPENED | Size: {position_size:.2f} | "
            f"CurrentExposure: {self.current_exposure:.2f}"
        )

        return True

    def close_position(self, position_size: float):
        """
        Closes position and reduces exposure.
        """

        self.current_exposure -= position_size

        if self.current_exposure < 0:
            self.current_exposure = 0.0

        log_event(
            f"RISK_POSITION_CLOSED | Size: {position_size:.2f} | "
            f"CurrentExposure: {self.current_exposure:.2f}"
        )
