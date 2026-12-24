"""AEAC signal-conditioning tests (tests-first).

Pins Layer 3 of the design spec: hysteresis bands (entry/exit
thresholds), minimum dwell time between transitions, and tunability by
the adaptive meta-controller (Layer 5) within configured limits.
Design: docs/superpowers/specs/2026-06-21-aeac-design.md §3.3.

These tests are EXPECTED TO FAIL until aeac-06-conditioning-
implementation lands energy/src/aeac/conditioning/.  All clocks are
fake; no real time is ever spent.
"""

import os
import sys
import unittest
from datetime import datetime, timedelta, timezone

SRC_DIR = os.path.dirname(os.path.abspath(__file__))
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

T0 = datetime(2026, 6, 21, 12, 0, 0, tzinfo=timezone.utc)
SOLAR = "solar_production"
SOC = "battery_soc"
PRICE = "grid_price"


def require_aeac(submodule):
    """Import aeac.<submodule> or fail with the missing-contract message."""
    import importlib

    try:
        return importlib.import_module("aeac." + submodule)
    except ImportError as exc:
        raise AssertionError(
            "AEAC contract missing: aeac.%s is not implemented yet. "
            "This failure is expected before aeac-06-conditioning-"
            "implementation lands energy/src/aeac/conditioning/ "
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
    """Build the pinned conditioner with the spec's example bands."""
    conditioning = require_aeac("conditioning")
    bands = {
        PRICE: conditioning.HysteresisBand(
            entry=0.38, exit=0.32, direction=conditioning.DIRECTION_ABOVE
        ),
        SOC: conditioning.HysteresisBand(
            entry=30.0, exit=35.0, direction=conditioning.DIRECTION_BELOW
        ),
    }
    return conditioning.SignalConditioner(
        clock=clock, bands=bands, dwell_seconds=dwell_seconds
    )


class AeacBandContract(unittest.TestCase):
    """Hysteresis bands validate their direction at construction."""

    def test_above_band_requires_entry_above_exit(self):
        conditioning = require_aeac("conditioning")
        band = conditioning.HysteresisBand(entry=0.38, exit=0.32)
        self.assertEqual(band.direction, conditioning.DIRECTION_ABOVE)
        with self.assertRaises(ValueError):
            conditioning.HysteresisBand(entry=0.32, exit=0.38)

    def test_below_band_requires_entry_below_exit(self):
        conditioning = require_aeac("conditioning")
        band = conditioning.HysteresisBand(
            entry=30.0, exit=35.0, direction=conditioning.DIRECTION_BELOW
        )
        self.assertEqual(band.direction, conditioning.DIRECTION_BELOW)
        with self.assertRaises(ValueError):
            conditioning.HysteresisBand(
                entry=35.0, exit=30.0, direction=conditioning.DIRECTION_BELOW
            )


class AeacHysteresisContract(unittest.TestCase):
    """In-band noise never flips a level; crossings do, once."""

    def setUp(self):
        self.clock = FakeClock(T0)
        self.conditioner = make_conditioner(self.clock, dwell_seconds=60.0)

    def test_initial_level_low(self):
        level = self.conditioner.update(PRICE, 0.35)  # inside the band
        self.assertEqual(level, "low")

    def test_entry_crossing_goes_high(self):
        level = self.conditioner.update(PRICE, 0.38)
        self.assertEqual(level, "high")

    def test_exit_crossing_goes_low(self):
        # Correction (2026-12-24, caught at aeac-06 implementation): the
        # band-semantics tests run with dwell_seconds=0.0 — a dwell-gated
        # conditioner correctly holds a same-instant exit crossing
        # (see AeacDwellContract), so this test needs its own store.
        conditioner = make_conditioner(self.clock, dwell_seconds=0.0)
        conditioner.update(PRICE, 0.38)
        level = conditioner.update(PRICE, 0.32)
        self.assertEqual(level, "low")

    def test_in_band_holds_low(self):
        for _ in range(3):
            self.assertEqual(
                self.conditioner.update(PRICE, 0.35), "low"
            )

    def test_in_band_holds_high(self):
        self.conditioner.update(PRICE, 0.38)
        for _ in range(3):
            self.assertEqual(
                self.conditioner.update(PRICE, 0.35), "high"
            )

    def test_threshold_oscillation_never_toggles(self):
        """Price bouncing around the entry value must not flap the level."""
        self.conditioner.update(PRICE, 0.36)  # in band, low
        for value in (0.37, 0.35, 0.37, 0.35, 0.36):
            self.assertEqual(
                self.conditioner.update(PRICE, value), "low"
            )

    def test_soc_reserve_boundary(self):
        """Below-direction band: breach at entry, clear at exit, hold between.

        Correction (2026-12-24, caught at aeac-06 implementation): runs
        with dwell_seconds=0.0 — the clear-at-exit crossing happens at
        the same clock instant as the breach, which the dwell gate (60s
        in setUp) must hold; the band itself is what this test pins.
        """
        conditioner = make_conditioner(self.clock, dwell_seconds=0.0)
        self.assertEqual(conditioner.update(SOC, 30.0), "high")
        self.assertEqual(conditioner.update(SOC, 33.0), "high")  # in band
        self.assertEqual(conditioner.update(SOC, 35.0), "low")


class AeacDwellContract(unittest.TestCase):
    """A transition happens only after dwell since the last transition."""

    def setUp(self):
        self.clock = FakeClock(T0)
        self.conditioner = make_conditioner(self.clock, dwell_seconds=60.0)

    def test_dwell_gates_rapid_transition(self):
        self.assertEqual(self.conditioner.update(PRICE, 0.38), "high")
        self.clock.advance(10)
        self.assertEqual(
            self.conditioner.update(PRICE, 0.31),
            "high",
            "inside the dwell window the exit crossing is held",
        )
        self.clock.advance(51)  # 61s after the last transition
        self.assertEqual(self.conditioner.update(PRICE, 0.31), "low")

    def test_rejected_attempt_does_not_reset_dwell(self):
        """The dwell clock runs from the last transition, not from the
        rejected attempt (the 'dwell timer resets incorrectly' edge)."""
        self.assertEqual(self.conditioner.update(PRICE, 0.38), "high")
        self.clock.advance(10)
        self.conditioner.update(PRICE, 0.31)  # rejected by dwell
        self.clock.advance(51)  # 61s after the TRANSITION, only 41 after
        self.assertEqual(
            self.conditioner.update(PRICE, 0.31),
            "low",
            "a rejected attempt must not restart the dwell window",
        )

    def test_dwell_is_per_kind(self):
        self.assertEqual(self.conditioner.update(PRICE, 0.38), "high")
        self.clock.advance(10)
        self.assertEqual(
            self.conditioner.update(SOC, 25.0),
            "high",
            "each signal has its own dwell clock",
        )

    def test_zero_dwell_allows_immediate_back_and_forth(self):
        self.conditioner.set_dwell(0.0)
        self.assertEqual(self.conditioner.update(PRICE, 0.38), "high")
        self.assertEqual(self.conditioner.update(PRICE, 0.31), "low")
        self.assertEqual(self.conditioner.update(PRICE, 0.38), "high")


class AeacTuningContract(unittest.TestCase):
    """The adaptive layer may retune dwell and bands within limits."""

    def setUp(self):
        self.clock = FakeClock(T0)
        self.conditioner = make_conditioner(self.clock, dwell_seconds=60.0)

    def test_set_dwell_within_limits(self):
        self.conditioner.set_dwell(300.0)
        self.conditioner.set_dwell(0.0)
        self.conditioner.set_dwell(3600.0)

    def test_set_dwell_outside_limits_rejected(self):
        with self.assertRaises(ValueError):
            self.conditioner.set_dwell(3600.5)
        with self.assertRaises(ValueError):
            self.conditioner.set_dwell(-1.0)

    def test_set_band_retunes_immediately(self):
        conditioning = require_aeac("conditioning")
        self.conditioner.set_band(
            PRICE,
            conditioning.HysteresisBand(entry=0.50, exit=0.40),
        )
        self.assertEqual(
            self.conditioner.update(PRICE, 0.45),
            "low",
            "0.45 is in-band under the new band (was an entry under the old)",
        )
        self.assertEqual(self.conditioner.update(PRICE, 0.55), "high")

    def test_unknown_kind_raises(self):
        with self.assertRaises(KeyError):
            self.conditioner.update(SOLAR, 1000.0)


if __name__ == "__main__":
    unittest.main()
