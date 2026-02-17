"""
SPIS Audit Logging System

Centralized logging utility used across the system.
Ensures consistent audit trail formatting.

Supports both:
- audit_log()
- log_event()  (backward compatibility)
"""

import os
from datetime import datetime

LOG_DIRECTORY = "logs"
LOG_FILE = os.path.join(LOG_DIRECTORY, "audit.log")


def _ensure_log_directory():
    if not os.path.exists(LOG_DIRECTORY):
        os.makedirs(LOG_DIRECTORY)


def _write_log(message: str):
    _ensure_log_directory()
    timestamp = datetime.utcnow().isoformat()
    log_entry = f"[AUDIT] {timestamp} | {message}"

    print(log_entry)

    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(log_entry + "\n")


def audit_log(message: str):
    """
    Preferred logging function.
    """
    _write_log(message)


def log_event(message: str):
    """
    Backward compatibility function.
    Some older modules still use log_event().
    """
    _write_log(message)
