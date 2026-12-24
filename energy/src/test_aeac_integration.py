"""AEAC end-to-end integration tests (tests-first).

Pins the composed Guarded Decision Cycle: telemetry ingestion ->
conditioned state -> rule arbitration -> dispatcher, with a fake
command sink (the V1 no-op dispatcher) and zero real hardware, bus
subscriptions, sleeps, or randomness.

These tests are EXPECTED TO FAIL until aeac-14-integration-
implementation lands energy/src/aeac/integration/.  Weather and all
external IoT stay monitoring-only: no control path exists for them.

Pinned API for aeac-14:
  aeac.integration.Controller(clock, ttl_seconds, reserve_floor_soc,
      economic_price_entry, dwell_seconds, command_ttl_seconds,
      capabilities=contracts.SUPPORTED_INTENTS)
    .handle_reading(kind, value, timestamp, source=...) -> IngestResult
    .tick() -> Optional[DispatchResult]  (None: nothing fired, or the
        decision is unchanged from the last dispatch — the
        pipeline-level bouncing prevention)
    .last_intent / .dispatch_count for audit
"""

import os
import sys
import unittest
from datetime import datetime, timedelta, timezone

SRC_DIR = os.path.dirname(os.path.abspath(__file__))
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

T0 = datetime(2026, 6, 21, 12, 0, 0, tzinfo=timezone.utc)
SOC = "battery_soc"
PRICE = "grid_price"
WEATHER = "weather"


from _aeac_test_support import require_aeac


class FakeClock:
    """Deterministic clock: fixed start, advanced by the test."""

    def __init__(self, start):
        self.now = start

    def __call__(self):
        return self.now

    def advance(self, seconds):
        self.now = self.now + timedelta(seconds=seconds)


def make_controller(clock, **overrides):
    integration = require_aeac("integration")
    return integration.Controller(clock=clock, **overrides)


def feed_fresh(controller, soc=55.0, price=0.40, at=None):
    at = at or T0
    assert controller.handle_reading(SOC, soc, at).accepted
    assert controller.handle_reading(PRICE, price, at).accepted


class AeacEconomicCycleContract(unittest.TestCase):
    """A healthy high-price cycle dispatches exactly one economic intent."""

    def setUp(self):
        self.clock = FakeClock(T0)
        self.controller = make_controller(self.clock)

    def test_normal_economic_intent_dispatches(self):
        feed_fresh(self.controller)
        result = self.controller.tick()
        self.assertIsNotNone(result)
        self.assertTrue(result.dispatched)
        rules = require_aeac("rules")
        self.assertEqual(self.controller.last_intent.kind, "set_mode")
        self.assertEqual(self.controller.last_intent.value, rules.ECONOMIC_MODE)
        self.assertEqual(self.controller.dispatch_count, 1)

    def test_unchanged_decision_not_redispatched(self):
        feed_fresh(self.controller)
        self.controller.tick()
        # Same data, fresh clock: the identical decision must not mint
        # a second command (pipeline-level bouncing prevention).
        self.clock.advance(120)
        self.assertIsNone(self.controller.tick())
        self.assertEqual(self.controller.dispatch_count, 1)

    def test_bouncing_price_does_not_flap(self):
        feed_fresh(self.controller, price=0.40)
        self.assertTrue(self.controller.tick().dispatched)
        self.controller.handle_reading(PRICE, 0.20, self.clock())  # low
        self.assertIsNone(self.controller.tick(), "low price fires nothing")
        self.controller.handle_reading(PRICE, 0.40, self.clock())  # high again
        self.assertIsNone(
            self.controller.tick(),
            "the same economic decision must not re-dispatch",
        )
        self.assertEqual(self.controller.dispatch_count, 1)

    def test_changed_decision_dispatches(self):
        feed_fresh(self.controller, price=0.20)
        self.assertIsNone(self.controller.tick())
        # SoC crashes below the floor: a different decision dispatches.
        self.controller.handle_reading(SOC, 20.0, self.clock())
        result = self.controller.tick()
        self.assertIsNotNone(result)
        self.assertTrue(result.dispatched)
        self.assertEqual(self.controller.last_intent.kind, "set_min_soc")
        # Correction (2026-12-24, caught at aeac-14 implementation): the
        # first tick fired nothing (price 0.20, SoC fine), so this
        # reserve dispatch is the FIRST — count 1, not 2.
        self.assertEqual(self.controller.dispatch_count, 1)


class AeacFailSafeCycleContract(unittest.TestCase):
    """Stale telemetry forces the protection mode through the pipeline."""

    def setUp(self):
        self.clock = FakeClock(T0)
        self.controller = make_controller(self.clock)

    def test_stale_telemetry_fail_safe(self):
        feed_fresh(self.controller)
        self.clock.advance(301)  # both criticals past TTL
        result = self.controller.tick()
        self.assertIsNotNone(result)
        self.assertTrue(result.dispatched)
        rules = require_aeac("rules")
        self.assertEqual(self.controller.last_intent.value, rules.SAFE_MODE)

    def test_recovery_dispatches_a_new_decision(self):
        feed_fresh(self.controller)
        self.clock.advance(301)
        self.controller.tick()  # fail-safe dispatch
        self.clock.advance(120)
        feed_fresh(self.controller, at=self.clock())  # telemetry recovers
        result = self.controller.tick()
        self.assertIsNotNone(result)
        self.assertEqual(
            self.controller.last_intent.kind, "set_mode",
            "recovery returns to economic control",
        )


class AeacIngestSanitizationRegression(unittest.TestCase):
    """Regression for the roborev 15004 Medium finding.

    The seam must not leak a TypeError to a caller passing a
    gateway-parsed numeric string; the sanitizer refuses it as
    data like any other malformed value.
    """

    def setUp(self):
        self.clock = FakeClock(T0)
        self.controller = make_controller(self.clock)

    def test_string_value_refused_sanitized(self):
        result = self.controller.handle_reading(SOC, "55", T0)
        self.assertFalse(
            result.accepted,
            "a non-numeric value must be refused as invalid data, "
            "not raise TypeError (roborev 15004)",
        )
        self.assertEqual(result.reason, "invalid value")


class AeacCapabilityFallbackContract(unittest.TestCase):
    """An empty capability map refuses everything; the pipeline survives."""

    def test_unsupported_capability_falls_back(self):
        clock = FakeClock(T0)
        controller = make_controller(clock, capabilities=frozenset())
        feed_fresh(controller)
        result = controller.tick()
        self.assertIsNotNone(result, "a decision was made")
        self.assertFalse(
            result.dispatched, "the dispatcher refuses what it cannot do"
        )
        # The pipeline is intact: fresh readings still ingest.
        accepted = controller.handle_reading(SOC, 55.0, clock())
        self.assertTrue(accepted.accepted)


class AeacScopeContract(unittest.TestCase):
    """Weather and external IoT are monitoring-only; instances isolated."""

    def test_weather_is_not_a_control_path(self):
        clock = FakeClock(T0)
        controller = make_controller(clock)
        result = controller.handle_reading(WEATHER, 0.5, T0)
        self.assertFalse(
            result.accepted, "weather must not enter the control pipeline"
        )

    def test_controller_instances_are_isolated(self):
        clock = FakeClock(T0)
        fed = make_controller(clock)
        unfed = make_controller(clock)
        feed_fresh(fed)
        self.assertTrue(fed.tick().dispatched)
        result = unfed.tick()  # no telemetry ever fed to this one
        self.assertTrue(result.dispatched)
        rules = require_aeac("rules")
        self.assertEqual(
            unfed.last_intent.value, rules.SAFE_MODE,
            "the unfed controller fails safe on its own empty state",
        )
        self.assertEqual(fed.dispatch_count, 1)
        self.assertEqual(unfed.dispatch_count, 1)


if __name__ == "__main__":
    unittest.main()
