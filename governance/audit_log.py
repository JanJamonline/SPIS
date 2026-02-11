"""
SPIS Audit Logging Module

All state transitions and governance events must be logged.
"""

import datetime


def log_event(message: str):
    timestamp = datetime.datetime.utcnow().isoformat()
    print(f"[AUDIT] {timestamp} | {message}")
