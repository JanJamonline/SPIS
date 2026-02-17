"""
SPIS Controlled Override Mechanism

Overrides:
- Require valid approval ID
- Must reference EMERGENCY_OVERRIDE approval type
- Are permanently logged
"""

from governance.audit_log import log_event
from human.approvals import ApprovalRegistry, ApprovalError


class OverrideError(Exception):
    pass


class OverrideController:
    def __init__(self, approval_registry: ApprovalRegistry):
        self.approval_registry = approval_registry
        self.active_overrides = {}

    def activate_override(self, approval_id: str):
        """
        Activates override only if:
        - Approval exists
        - Approval type is EMERGENCY_OVERRIDE
        """

        approval = self.approval_registry.get_approval(approval_id)

        if not approval:
            raise OverrideError("Invalid approval ID.")

        if approval["approval_type"] != "EMERGENCY_OVERRIDE":
            raise OverrideError(
                "Override requires EMERGENCY_OVERRIDE approval type."
            )

        self.active_overrides[approval_id] = approval

        log_event(
            f"OVERRIDE_ACTIVATED | ID: {approval_id} | "
            f"Approver: {approval['approver']} | "
            f"Reason: {approval['reason']}"
        )

        return True

    def deactivate_override(self, approval_id: str):
        if approval_id not in self.active_overrides:
            raise OverrideError("Override not active.")

        approval = self.active_overrides.pop(approval_id)

        log_event(
            f"OVERRIDE_DEACTIVATED | ID: {approval_id} | "
            f"Approver: {approval['approver']}"
        )

        return True
