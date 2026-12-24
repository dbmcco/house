"""AEAC adaptive meta-controller: stability monitoring, dwell tuning.

Implements Layer 5 of the design spec: the controller watches its own
transition frequency inside a trailing window and, when it exceeds
the bounce threshold, increases the conditioner's minimum dwell time
one conservative step at a time — bounded by the conditioning cap,
monotonic (never wound back down by this layer), and recorded with a
reason in tuning_log.

V1 policy (pinned by energy/src/test_aeac_adaptive.py): dwell-only
tuning.  Hysteresis bands are never touched — widening the SoC band
could delay the reserve-breach signal, and the rule engine arbitrates
on the raw StateSnapshot, so reserve protection never waits on
conditioning.  No predictive optimizer or ML model exists here.

Pinned by energy/src/test_aeac_adaptive.py.
"""

from datetime import datetime, timedelta
from typing import Callable, List, Optional, Tuple

from aeac.conditioning import MAX_DWELL_SECONDS, SignalConditioner


class MetaController:
    """Bounce detector and conservative dwell tuner for one conditioner."""

    def __init__(
        self,
        conditioner: SignalConditioner,
        clock: Callable[[], datetime],
        window_seconds: float,
        bounce_threshold: int,
        dwell_step_seconds: float,
    ):
        self._conditioner = conditioner
        self._clock = clock
        self._window_seconds = window_seconds
        self._bounce_threshold = bounce_threshold
        self._dwell_step_seconds = dwell_step_seconds
        self._transitions: List[Tuple[str, datetime]] = []
        # Every applied tuning: (at, old_dwell, new_dwell, reason).
        self.tuning_log: List[Tuple[datetime, float, float, str]] = []

    def note_transition(self, kind: str, at: datetime) -> None:
        """Record one observed state transition (fed by the pipeline)."""
        self._transitions.append((kind, at))

    def tune(self) -> Optional[float]:
        """Raise dwell one step if transition frequency is too high.

        Returns the new dwell when tuning was applied (possibly clamped
        at the cap), or None when the controller is stable.  Dwell is
        never decreased here: stability is rewarded by leaving the
        widened window in place.

        Corrected 2026-12-24 (roborev 14981): transitions are counted
        per kind -- a mixed burst across price and SoC must not trip
        tuning when neither signal bounced on its own -- and entries
        aged out of the window are pruned so the observation log stays
        bounded in a long-running pipeline.
        """
        now = self._clock()
        window_start = now - timedelta(seconds=self._window_seconds)
        # Prune aged-out entries first; the list stays bounded by the
        # observation rate inside one window (roborev 14981 finding 1).
        self._transitions = [
            (kind, at)
            for kind, at in self._transitions
            if at >= window_start
        ]
        counts = {}
        for kind, _at in self._transitions:
            counts[kind] = counts.get(kind, 0) + 1
        hottest_kind = None
        hottest = 0
        for kind, count in counts.items():
            if count > hottest:
                hottest_kind, hottest = kind, count
        if hottest <= self._bounce_threshold:
            return None
        current = self._conditioner.dwell_seconds
        new_dwell = min(
            current + self._dwell_step_seconds, MAX_DWELL_SECONDS
        )
        self._conditioner.set_dwell(new_dwell)
        reason = (
            "transition frequency %d on %s above threshold %d "
            "inside %rs window"
            % (hottest, hottest_kind, self._bounce_threshold,
               self._window_seconds)
        )
        self.tuning_log.append((now, current, new_dwell, reason))
        return new_dwell
