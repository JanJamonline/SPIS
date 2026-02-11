"""
SPIS Freeze Enforcement Module

This module enforces the SPIS version freeze rules.
If SPIS is not frozen, the system must not operate.
"""

from config.version import get_version, is_frozen


class FreezeViolationError(Exception):
    """Raised when SPIS version rules are violated."""
    pass


def enforce_freeze():
    """
    Ensures SPIS is running in frozen mode.
    Raises an error if freeze conditions are not met.
    """

    version = get_version()
    frozen = is_frozen()

    if not frozen:
        raise FreezeViolationError(
            f"SPIS version {version} is NOT frozen. "
            "Operation is prohibited under governance rules."
        )

    return f"SPIS v{version} is frozen and valid."


def assert_version(expected_version: str):
    """
    Ensures the running version matches expected version.
    """

    current_version = get_version()

    if current_version != expected_version:
        raise FreezeViolationError(
            f"Version mismatch. Expected {expected_version}, "
            f"but running {current_version}."
        )

    return True
