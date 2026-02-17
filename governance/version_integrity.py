"""
SPIS Version Integrity & Rollback Enforcement

Ensures:
- Frozen version cannot be modified silently
- File integrity is validated at runtime
"""

import hashlib
import os
from governance.audit_log import log_event


INTEGRITY_FILE = "config/version.lock"


CORE_PATHS = [
    "core",
    "governance",
    "regime",
    "signals",
    "human",
]


class IntegrityError(Exception):
    pass


def _hash_file(filepath):
    sha = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(4096):
            sha.update(chunk)
    return sha.hexdigest()


def _collect_project_hash():
    sha = hashlib.sha256()

    for folder in CORE_PATHS:
        for root, _, files in os.walk(folder):
            for file in sorted(files):
                if file.endswith(".py"):
                    path = os.path.join(root, file)
                    sha.update(_hash_file(path).encode())

    return sha.hexdigest()


def create_integrity_lock():
    """
    Creates version lock file for frozen release.
    Should only be run once after freeze.
    """

    fingerprint = _collect_project_hash()

    with open(INTEGRITY_FILE, "w", encoding="utf-8") as f:
        f.write(fingerprint)

    log_event("VERSION_LOCK_CREATED")

    return fingerprint


def verify_integrity():
    """
    Verifies runtime integrity of frozen version.
    """

    if not os.path.exists(INTEGRITY_FILE):
        raise IntegrityError("Integrity lock file missing.")

    current_hash = _collect_project_hash()

    with open(INTEGRITY_FILE, "r", encoding="utf-8") as f:
        stored_hash = f.read().strip()

    if current_hash != stored_hash:
        raise IntegrityError(
            "Frozen version integrity violation detected."
        )

    log_event("VERSION_INTEGRITY_VERIFIED")
    return True
