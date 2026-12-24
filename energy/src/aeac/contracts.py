"""AEAC public contracts, pinned by energy/src/test_aeac_contracts.py.

Telemetry input shape (Layer 1), command intent shape (Layer 6), the
V1 supported-intent allowlist (gateway configuration only — no
external IoT control in V1), and the energy-local persistence
boundary (Layer 2).
"""

import os
from dataclasses import dataclass
from datetime import datetime
from typing import Union

# State persistence is module-local: energy/src/aeac/state (pinned by
# test_aeac_contracts.py; nothing outside this package is written).
PERSISTENCE_DIR = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "state"
)

# V1 may only target Enphase gateway configuration intents.  The
# capability audit holds that battery-settings cloud writes are not
# safe as an adaptive loop yet, so dispatch of these intents is
# simulator/no-op in V1.
SUPPORTED_INTENTS = frozenset({"set_min_soc", "set_max_soc", "set_mode"})


@dataclass(frozen=True)
class TelemetryReading:
    """One sanitized telemetry input with full audit provenance."""

    source: str
    kind: str
    value: float
    timestamp: datetime


@dataclass(frozen=True)
class CommandIntent:
    """One idempotent configuration intent, auditable by construction.

    value is numeric for set_min_soc/set_max_soc and a mode name for
    set_mode (SAFE_MODE/ECONOMIC_MODE in aeac.rules).
    """

    kind: str
    value: Union[float, str]
    command_id: str
    reason: str