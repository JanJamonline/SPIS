"""
SPIS Version Configuration
This file defines the immutable system version.

SPIS v1.0 is frozen.
Any structural or governance changes require version increment.
"""

MAJOR = 1
MINOR = 0
PATCH = 0

VERSION = f"{MAJOR}.{MINOR}.{PATCH}"

FROZEN = True


def get_version():
    return VERSION


def is_frozen():
    return FROZEN
