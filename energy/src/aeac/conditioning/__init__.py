"""AEAC signal conditioning: hysteresis bands and dwell gating.

Implements Layer 3 of the design spec: entry/exit threshold bands
(noise resistance), a minimum dwell time between transitions (anti-
flapping), and tunable dwell/band parameters for the adaptive
meta-controller (Layer 5).  All timing flows through an injected
clock; no wall-clock sleeps exist anywhere in this module.

Pinned by energy/src/test_aeac_conditioning.py.
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Callable, Dict

LOW = "low"
HIGH = "high"

DIRECTION_ABOVE = "above"
DIRECTION_BELOW = "below"

# The adaptive layer may retune dwell within these bounds.
MIN_DWELL_SECONDS = 0.0
MAX_DWELL_SECONDS = 3600.0


@dataclass(frozen=True)
class HysteresisBand:
    """Entry/exit thresholds around one signal.

    direction DIRECTION_ABOVE (default): value >= entry enters HIGH,
    value <= exit returns to LOW, entry must exceed exit.
    direction DIRECTION_BELOW: value <= entry enters HIGH (e.g. a
    reserve breach), value >= exit returns to LOW, entry must be
    below exit.  Between the thresholds the level holds — that band
    is the noise resistance.
    """

    entry: float
    exit: float
    direction: str = DIRECTION_ABOVE

    def __post_init__(self):
        if self.direction not in (DIRECTION_ABOVE, DIRECTION_BELOW):
            raise ValueError("unknown direction: %r" % self.direction)
        if self.direction == DIRECTION_ABOVE and not self.entry > self.exit:
            raise ValueError(
                "above-band requires entry > exit (got %r, %r)"
                % (self.entry, self.exit)
            )
        if self.direction == DIRECTION_BELOW and not self.entry < self.exit:
            raise ValueError(
                "below-band requires entry < exit (got %r, %r)"
                % (self.entry, self.exit)
            )


class SignalConditioner:
    """Dwell-gated hysteresis per signal kind.

    A demanded transition happens only if dwell_seconds have passed
    since that kind's last actual transition; a rejected attempt never
    restarts the window (the timer runs from the last transition).
    """

    def __init__(
        self,
        clock: Callable[[], datetime],
        bands: Dict[str, HysteresisBand],
        dwell_seconds: float,
    ):
        if not MIN_DWELL_SECONDS <= dwell_seconds <= MAX_DWELL_SECONDS:
            raise ValueError(
                "dwell_seconds %r outside [%r, %r]"
                % (dwell_seconds, MIN_DWELL_SECONDS, MAX_DWELL_SECONDS)
            )
        self._clock = clock
        self._bands: Dict[str, HysteresisBand] = dict(bands)
        self._dwell_seconds = dwell_seconds
        self._levels: Dict[str, str] = {kind: LOW for kind in bands}
        self._last_transition: Dict[str, datetime] = {}

    def set_dwell(self, seconds: float) -> None:
        """Adaptive-layer hook: retune the dwell window, within limits."""
        if not MIN_DWELL_SECONDS <= seconds <= MAX_DWELL_SECONDS:
            raise ValueError(
                "dwell_seconds %r outside [%r, %r]"
                % (seconds, MIN_DWELL_SECONDS, MAX_DWELL_SECONDS)
            )
        self._dwell_seconds = seconds

    def set_band(self, kind: str, band: HysteresisBand) -> None:
        """Adaptive-layer hook: retune one signal's hysteresis band."""
        self._bands[kind] = band

    @property
    def dwell_seconds(self) -> float:
        """Current dwell window (read-only; the adaptive layer tunes it)."""
        return self._dwell_seconds

    def update(self, kind: str, value: float) -> str:
        """Condition one reading; return the kind's current level."""
        band = self._bands[kind]  # unknown kinds raise KeyError
        current = self._levels.get(kind, LOW)
        wanted = self._wanted_level(band, value)
        if wanted is None or wanted == current:
            return current
        now = self._clock()
        last = self._last_transition.get(kind)
        if (
            last is not None
            and (now - last).total_seconds() < self._dwell_seconds
        ):
            return current  # held by dwell; the window is NOT reset
        self._levels[kind] = wanted
        self._last_transition[kind] = now
        return wanted

    @staticmethod
    def _wanted_level(band: HysteresisBand, value: float):
        if band.direction == DIRECTION_ABOVE:
            if value >= band.entry:
                return HIGH
            if value <= band.exit:
                return LOW
        else:  # DIRECTION_BELOW
            if value <= band.entry:
                return HIGH
            if value >= band.exit:
                return LOW
        return None  # inside the band: hold the current level
