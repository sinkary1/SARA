"""
==========================================================
SARA System States
==========================================================
"""

from enum import Enum


class SystemState(Enum):
    OFFLINE = "OFFLINE"
    BOOTING = "BOOTING"
    READY = "READY"

    THINKING = "THINKING"
    EXECUTING = "EXECUTING"
    LEARNING = "LEARNING"

    ERROR = "ERROR"

    SHUTDOWN = "SHUTDOWN"