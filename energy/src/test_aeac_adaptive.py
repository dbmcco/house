"""AEAC adaptive meta-controller tests (tests-first).

Pins Layer 5 of the design spec: stability monitoring (transition
frequency inside a trailing window) and conservative auto-tuning
(dwell increases, bounded and monotonic).  Design §3.5: if transition
frequency exceeds a threshold, the controller widens hysteresis or
increases minimum dwell.

V1 policy pinned here, deliberately narrow: the meta-controller tunes
DWELL ONLY and never touches hysteresis bands — widening the SoC
band could delay the reserve-breach signal, while dwell cannot lower
safety (the rule engine arbitrates on the raw snapshot, so reserve
protection never waits on conditioning).  This satisfies "adaptation
never lowers safety reserve" structurally.

These tests are EXPECTED TO FAIL until aeac-10-adaptive-implementation
lands energy/src/aeac/adaptive/.  All clocks are fake.
"""

import os
import sys
import unittest
from datetime import datetime, timedelta, timezone

SRC_DIR = os.path.dirname(os.path.abspath(__file__))
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

T0 = datetime(2026, 6, 21, 12, 0, 0, tzinfo=timezone.utc)
PRICE = "grid_price"
SOC = "battery_soc"


def require_aeac(submodule):
    """Import aeac.<submodule> or fail with the missing-contract message."""
    import importlib

    try:
        return importlib.import_module("aeac." + submodule)
    except ImportError as exc:
        raise AssertionError(
            "AEAC contract missing: aeac.%s is not implemented yet. "
            "This failure is expected before aeac-10-adaptive-"
            "implementation lands energy/src/aeac/adaptive/ "
            "(tests-first)." % submodule
        ) from exc


class FakeClock:
    """Deterministic clock: fixed start, advanced by the test."""

    def __init__(self, start):
        self.now = start

    def __call__(self):
        return self.now

    def advance(self, seconds):
        self.now = self.now + timedelta(seconds=seconds)


def make_conditioner(clock, dwell_seconds=60.0):
    conditioning = require_aeac("conditioning")
    bands = {
        PRICE: conditioning.HysteresisBand(entry=0.38, exit=0.32),
    }
    return conditioning.SignalConditioner(
        clock=clock, bands=bands, dwell_seconds=dwell_seconds
    )


def make_meta(conditioner, clock, window=600.0, threshold=4, step=60.0):
    adaptive = require_aeac("adaptive")
    return adaptive.MetaController(
        conditioner=conditioner,
        clock=clock,
        window_seconds=window,
        bounce_threshold=threshold,
        dwell_step_seconds=step,
    )


def burst(meta, count, end_at, spacing=30):
    """Note <count> transitions ending at end_at (deterministic fixture)."""
    for i in range(count):
        meta.note_transition(PRICE, end_at - timedelta(seconds=spacing * i))


class AeacStabilityMonitoringContract(unittest.TestCase):
    """The meta-controller detects frequency, not raw counts."""

    def setUp(self):
        self.clock = FakeClock(T0)
        self.conditioner = make_conditioner(self.clock)
        self.meta = make_meta(self.conditioner, self.clock)

    def test_empty_history_never_tunes(self):
        self.assertIsNone(self.meta.tune())
        self.assertEqual(self.conditioner.update(PRICE, 0.38), "high")

    def test_insufficient_history_does_not_tune(self):
        burst(self.meta, 4, T0)  # exactly at threshold, not above
        self.assertIsNone(self.meta.tune())

    def test_frequency_above_threshold_tunes(self):
        burst(self.meta, 5, T0)  # above threshold inside the window
        self.assertEqual(self.meta.tune(), 120.0)

    def test_aged_out_burst_does_not_tune(self):
        burst(self.meta, 6, T0 - timedelta(seconds=601))
        self.assertIsNone(
            self.meta.tune(), "transitions outside the window do not count"
        )


class AeacTuningPolicyContract(unittest.TestCase):
    """Tuning is conservative, monotonic, and capped."""

    def setUp(self):
        self.clock = FakeClock(T0)
        self.conditioner = make_conditioner(self.clock, dwell_seconds=60.0)
        self.meta = make_meta(self.conditioner, self.clock, step=60.0)

    def test_tune_takes_effect_on_the_conditioner(self):
        burst(self.meta, 5, T0)
        self.assertEqual(self.meta.tune(), 120.0)
        # Behavioral proof the conditioner's dwell really moved: an
        # exit crossing 61s after the last transition is held under
        # the new 120s dwell (it would flip under the old 60s).
        self.assertEqual(self.conditioner.update(PRICE, 0.38), "high")
        self.clock.advance(61)
        self.assertEqual(self.conditioner.update(PRICE, 0.31), "high")

    def test_quiet_period_never_decreases_dwell(self):
        burst(self.meta, 5, T0)
        self.meta.tune()  # dwell now 120
        self.clock.advance(3600)  # burst ages out; nothing bounces now
        self.assertIsNone(self.meta.tune(), "stability must not tune")
        self.clock.advance(10)
        self.conditioner.update(PRICE, 0.38)
        self.clock.advance(61)
        self.assertEqual(
            self.conditioner.update(PRICE, 0.31),
            "high",
            "dwell must never be wound back down by the meta-controller",
        )

    def test_dwell_cap_reached(self):
        clock = FakeClock(T0)
        conditioner = make_conditioner(clock, dwell_seconds=3540.0)
        meta = make_meta(conditioner, clock, step=60.0)
        burst(meta, 5, T0)
        self.assertEqual(meta.tune(), 3600.0)  # clamped at the cap
        burst(meta, 5, T0)
        self.assertEqual(meta.tune(), 3600.0)  # never exceeds the cap


class AeacSafetyBoundaryContract(unittest.TestCase):
    """Adaptation never touches hysteresis bands or safety reserve."""

    def setUp(self):
        self.clock = FakeClock(T0)
        self.conditioner = make_conditioner(self.clock, dwell_seconds=60.0)
        self.meta = make_meta(self.conditioner, self.clock)

    def test_tune_never_widens_bands(self):
        burst(self.meta, 5, T0)
        self.meta.tune()
        # Band unchanged, behaviorally: entry still 0.38 (0.40 goes
        # high — a widened entry would hold it low) and exit still
        # 0.32 (0.30 goes low once dwell allows — a widened exit
        # would hold it high).
        self.assertEqual(self.conditioner.update(PRICE, 0.40), "high")
        self.clock.advance(121)
        self.assertEqual(self.conditioner.update(PRICE, 0.30), "low")

    def test_meta_has_no_reserve_access(self):
        # The meta-controller holds only the conditioner: it has no
        # path to the rule engine or the reserve floor, so it cannot
        # lower safety reserve even if asked.
        for banned in ("reserve_floor", "floor", "rule_engine", "engine"):
            self.assertFalse(
                hasattr(self.meta, banned),
                "MetaController must not expose %r" % banned,
            )


if __name__ == "__main__":
    unittest.main()
