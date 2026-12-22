"""
==========================================================
SARA Version Information
==========================================================
"""

NAME = "SARA"
FULL_NAME = "Smart Autonomous Reasoning Assistant"

VERSION = "0.2.0"

AUTHOR = "Sayooj"

COPYRIGHT = "© 2026 SARA Project"


def get_version() -> str:
    """
    Returns the current version of SARA.
    """
    return VERSION


def get_banner() -> str:
    """
    Returns the startup banner.
    """
    return f"{FULL_NAME} ({VERSION})"