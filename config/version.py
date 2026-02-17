"""
SPIS Version Configuration

v1.1.1
Signal Integrity Engine Upgrade (Phase 1)
Frozen Production Build
"""

MAJOR = 1
MINOR = 1
PATCH = 1

VERSION = f"{MAJOR}.{MINOR}.{PATCH}"

# FROZEN PRODUCTION BUILD
FROZEN = True


def get_version():
    return VERSION


def is_frozen():
    return FROZEN
