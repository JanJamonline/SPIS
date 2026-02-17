"""
SPIS Human Approval Registry

Implements structured human approvals
as required by SPIS v1.0 governance.

All approvals:
- Require named approver
- Require non-empty reason
- Are logged to audit system
"""

import uuid
import datetime
from governance.audit_log import log_event


class ApprovalError(Exception):
    pass


class ApprovalRegistry:
    def __init__(self):
        self.approvals = {}

    def create_approval(self, approver_name: str, approval_type: str, reason: str):
        """
        Registers a structured human approval.

        approval_type examples:
        - STRUCTURAL_CHANGE
        - EMERGENCY_OVERRIDE
        - CONFIG_UPDATE
        """

        if not approver_name or not approver_name.strip():
            raise ApprovalError("Approver name is required.")

        if not reason or not reason.strip():
            raise ApprovalError("Approval reason is required.")

        approval_id = str(uuid.uuid4())
        timestamp = datetime.datetime.utcnow().isoformat()

        approval_record = {
            "approval_id": approval_id,
            "approver": approver_name.strip(),
            "approval_type": approval_type,
            "reason": reason.strip(),
            "timestamp": timestamp,
        }

        self.approvals[approval_id] = approval_record

        log_event(
            f"HUMAN_APPROVAL | ID: {approval_id} | "
            f"Type: {approval_type} | "
            f"Approver: {approver_name} | "
            f"Reason: {reason}"
        )

        return approval_id

    def get_approval(self, approval_id: str):
        return self.approvals.get(approval_id)
