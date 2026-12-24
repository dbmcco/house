"""AEAC state freshness and monotonicity tests (tests-first).

Pins the Layer 1/2 contracts of the Adaptive Enphase Autonomous
Controller: telemetry sanitization (stale/regressive/malformed
rejection), timestamp watermarks, and the coherent module-local
snapshot with explicit fail-safe flags.  Design spec:
docs/superpowers/specs/2026-06-21-aeac-design.md (Sections 3.1, 3.2, 4).

These tests are EXPECTED TO FAIL until aeac-04-state-implementation
lands the energy/src/aeac/state/ subpackage.  All clocks are fake and
all timestamps explicit; nothing here touches real telemetry.
"""

import os
import sys
import unittest
from types import SimpleNamespace
from dataclasses import fields
from datetime import datetime, timedelta, timezone

SRC_DIR = os.path.dirname(os.path.abspath(__file__))
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

T0 = datetime(2026, 6, 21, 12, 0, 0, tzinfo=timezone.utc)
SOLAR = "solar_production"
SOC = "battery_soc"
PRICE = "grid_price"


from _aeac_test_support import require_aeac


class FakeClock:
    """Deterministic clock: fixed start, advanced by the test."""

    def __init__(self, start):
        self.now = start

    def __call__(self):
        return self.now

    def advance(self, seconds):
        self.now = self.now + timedelta(seconds=seconds)


def make_store(clock, ttl_seconds=300.0, skew_seconds=60.0):
    """Build a StateStore against a fake clock (the pinned constructor)."""
    state = require_aeac("state")
    return state.StateStore(
        clock=clock,
        ttl_seconds=ttl_seconds,
        max_future_skew_seconds=skew_seconds,
    )


def reading(kind, value, timestamp, source="enphase_iq_gateway"):
    contracts = require_aeac("contracts")
    return contracts.TelemetryReading(
        source=source, kind=kind, value=value, timestamp=timestamp
    )


class AeacKindVocabularyContract(unittest.TestCase):
    """V1 telemetry is exactly solar, battery SoC proxy, and grid price."""

    def test_known_kinds_declared(self):
        state = require_aeac("state")
        known = getattr(state, "KNOWN_KINDS", None)
        self.assertIsNotNone(state.KNOWN_KINDS, "aeac.state.KNOWN_KINDS missing")
        self.assertEqual(
            set(known), {SOLAR, SOC, PRICE},
            "V1 telemetry kinds are exactly solar/SoC/price",
        )

    def test_critical_kinds_declared(self):
        state = require_aeac("state")
        critical = getattr(state, "CRITICAL_KINDS", None)
        self.assertIsNotNone(critical, "aeac.state.CRITICAL_KINDS missing")
        self.assertIn(SOC, critical, "battery SoC is always critical")

    def test_unknown_kind_rejected(self):
        clock = FakeClock(T0)
        store = make_store(clock)
        result = store.ingest(reading("weather", 0.5, T0))
        self.assertFalse(result.accepted, "kinds outside V1 must be rejected")


class AeacSanitizationContract(unittest.TestCase):
    """Layer 1: stale, regressive, missing-source, and malformed rejection."""

    def setUp(self):
        self.clock = FakeClock(T0)
        self.store = make_store(self.clock, ttl_seconds=300.0)

    def test_fresh_reading_accepted(self):
        result = self.store.ingest(reading(SOC, 55.0, T0 - timedelta(seconds=10)))
        self.assertTrue(result.accepted)

    def test_stale_reading_rejected(self):
        result = self.store.ingest(
            reading(SOC, 55.0, T0 - timedelta(seconds=301))
        )
        self.assertFalse(result.accepted)
        self.assertTrue(result.reason, "rejection must carry a reason")
        self.assertNotIn(SOC, self.store.snapshot().readings)

    def test_out_of_order_rejected(self):
        first = self.store.ingest(reading(PRICE, 0.38, T0))
        self.assertTrue(first.accepted)
        result = self.store.ingest(
            reading(PRICE, 0.35, T0 - timedelta(seconds=1))
        )
        self.assertFalse(result.accepted, "regressive timestamps are rejected")
        self.assertEqual(self.store.snapshot().watermark, T0)

    def test_duplicate_timestamp_accepted(self):
        self.store.ingest(reading(PRICE, 0.38, T0))
        result = self.store.ingest(reading(PRICE, 0.35, T0))
        self.assertTrue(result.accepted, "equal timestamps are not regressive")
        self.assertEqual(self.store.snapshot().watermark, T0)

    def test_non_numeric_value_rejected_safely(self):
        # Added 2026-12-24 (roborev 15004, Medium): a non-numeric
        # value must be refused as data by the sanitizer, not crash
        # the range checks with a TypeError -- the malformed-rejection
        # pin has to hold for any caller, not only well-typed floats.
        result = self.store.ingest(reading(SOC, "55", T0))
        self.assertFalse(
            result.accepted,
            "a non-numeric value must be rejected as invalid, not "
            "raise TypeError (roborev 15004)",
        )
        self.assertEqual(result.reason, "invalid value")

    def test_bool_value_rejected_safely(self):
        # Added 2026-12-24 (roborev 15092, Low): bool is a subclass of
        # int, so a JSON-style boolean passed the isinstance gate and
        # reached the range checks as 1 or 0 -- a $1 price reading from
        # a gateway decoding a numeric field as true/false.
        result = self.store.ingest(reading(PRICE, True, T0))
        self.assertFalse(
            result.accepted,
            "a boolean value must be rejected as invalid, not "
            "accepted as 1 (roborev 15092)",
        )
        self.assertEqual(result.reason, "invalid value")

    def test_future_skew_rejected(self):
        result = self.store.ingest(
            reading(SOC, 55.0, T0 + timedelta(seconds=61))
        )
        self.assertFalse(result.accepted, "far-future timestamps are rejected")

    def test_future_within_skew_accepted(self):
        result = self.store.ingest(
            reading(SOC, 55.0, T0 + timedelta(seconds=30))
        )
        self.assertTrue(result.accepted, "bounded clock skew is tolerated")

    def test_missing_source_rejected(self):
        for bad_source in ("", None):
            result = self.store.ingest(
                reading(SOC, 55.0, T0, source=bad_source)
            )
            self.assertFalse(
                result.accepted, "missing source must be rejected (%r)"
                % bad_source
            )

    def test_negative_price_rejected(self):
        result = self.store.ingest(reading(PRICE, -0.01, T0))
        self.assertFalse(result.accepted)

    def test_soc_out_of_range_rejected(self):
        for bad_value in (100.5, -0.5):
            result = self.store.ingest(reading(SOC, bad_value, T0))
            self.assertFalse(result.accepted, "SoC %r out of range" % bad_value)

    def test_negative_solar_rejected(self):
        result = self.store.ingest(reading(SOLAR, -1.0, T0))
        self.assertFalse(result.accepted)


class AeacWatermarkContract(unittest.TestCase):
    """The timestamp watermark advances only on accepted readings."""

    def test_watermark_starts_none(self):
        store = make_store(FakeClock(T0))
        self.assertIsNone(store.snapshot().watermark)

    def test_watermark_advances_on_accepted(self):
        clock = FakeClock(T0)
        store = make_store(clock)
        store.ingest(reading(SOC, 55.0, T0 - timedelta(seconds=60)))
        self.assertEqual(
            store.snapshot().watermark, T0 - timedelta(seconds=60)
        )
        store.ingest(reading(PRICE, 0.38, T0))
        self.assertEqual(store.snapshot().watermark, T0)

    def test_watermark_unchanged_on_rejection(self):
        clock = FakeClock(T0)
        store = make_store(clock)
        store.ingest(reading(PRICE, 0.38, T0))
        store.ingest(reading(PRICE, 0.10, T0 - timedelta(seconds=1)))
        self.assertEqual(store.snapshot().watermark, T0)


class AeacListenerContract(unittest.TestCase):
    """Layer 1 event listener: adapt raw telemetry events to the store.

    Added 2026-12-24 under the checker's rework judgment: the task
    brief names a listener. This pins the bus-agnostic adapter -- the
    core-bus subscription stays at the composition root because
    core/bus.py shadows the core/bus/ package -- so the listener
    accepts any object or mapping with telemetry fields and never
    imports a bus.
    """

    def setUp(self):
        self.clock = FakeClock(T0)
        self.store = make_store(self.clock, ttl_seconds=300.0)
        state = require_aeac("state")
        self.listener = state.TelemetryListener(store=self.store)

    def test_listener_routes_object_event(self):
        event = SimpleNamespace(
            kind=SOC, value=55.0, timestamp=T0, source="enphase_iq_gateway"
        )
        result = self.listener.listen(event)
        self.assertTrue(result.accepted)
        self.assertEqual(
            self.store.snapshot().readings[SOC].value, 55.0
        )

    def test_listener_routes_mapping_event(self):
        result = self.listener.listen(
            {"kind": PRICE, "value": 0.38, "timestamp": T0}
        )
        self.assertTrue(result.accepted)
        self.assertEqual(self.store.snapshot().watermark, T0)

    def test_listener_defaults_missing_source(self):
        result = self.listener.listen(
            {
                "kind": SOC,
                "value": 55.0,
                "timestamp": T0 - timedelta(seconds=10),
            }
        )
        self.assertTrue(result.accepted)
        self.assertEqual(
            self.store.snapshot().readings[SOC].source,
            "enphase_iq_gateway",
        )

    def test_listener_refuses_malformed_envelope(self):
        naive = datetime(2026, 6, 21, 12, 0, 0)
        for bad in (
            {"value": 55.0, "timestamp": T0},
            {"kind": SOC, "timestamp": T0},
            {"kind": SOC, "value": 55.0},
            {"kind": SOC, "value": 55.0, "timestamp": "now"},
            {"kind": SOC, "value": 55.0, "timestamp": naive},
        ):
            result = self.listener.listen(bad)
            self.assertFalse(
                result.accepted,
                "malformed envelopes must be refused, never raised",
            )
            self.assertEqual(result.reason, "malformed event")
        self.assertIsNone(self.store.snapshot().watermark)

    def test_listener_delegates_rejection_to_sanitizer(self):
        result = self.listener.listen(
            {"kind": "weather", "value": 0.5, "timestamp": T0}
        )
        self.assertFalse(result.accepted)
        self.assertEqual(result.reason, "unknown kind")


    def test_listener_routes_object_with_incidental_get_attribute(self):
        # roborev 15280 Low: dispatch must be isinstance(event, Mapping),
        # not hasattr(event, "get") — an unrelated get attribute must not
        # hijack field reads on a valid attribute object.
        class Widget:
            def get(self):  # unrelated method, not a mapping protocol
                return "widget-count"

        event = Widget()
        event.kind = SOC
        event.value = 55.0
        event.timestamp = T0
        result = self.listener.listen(event)
        self.assertTrue(result.accepted)
        self.assertEqual(self.store.snapshot().readings[SOC].value, 55.0)

    def test_listener_never_raises_when_get_attribute_raises(self):
        # roborev 15280 Low: a get that raises must never propagate out
        # of listen() — the never-raise-on-shape promise.
        class BadGet:
            def get(self, *args):
                raise RuntimeError("get must not be called")

        event = BadGet()
        event.kind = SOC
        event.value = 55.0
        event.timestamp = T0
        result = self.listener.listen(event)
        self.assertTrue(result.accepted)
        self.assertEqual(self.store.snapshot().readings[SOC].value, 55.0)

class AeacWatermarkRegression(unittest.TestCase):
    """Regression tests for the two roborev 14949 Medium findings.

    Added 2026-12-24 after the post-gate roborev review of 4f3e495
    (job 14949): the global uncapped watermark let one skewed or
    lagging feed poison ingestion for every other reading.
    """

    def test_skewed_reading_does_not_poison_watermark(self):
        # roborev 14949 finding 1: a reading accepted within the
        # future-skew tolerance must not push the watermark past the
        # clock and reject the next fresh telemetry of its kind.
        clock = FakeClock(T0)
        store = make_store(clock)
        skewed = store.ingest(reading(SOC, 55.0, T0 + timedelta(seconds=30)))
        self.assertTrue(skewed.accepted, "bounded clock skew is tolerated")
        clock.advance(1)
        fresh = store.ingest(reading(SOC, 56.0, T0 + timedelta(seconds=1)))
        self.assertTrue(
            fresh.accepted,
            "a future-dated reading within skew must not advance the "
            "watermark past the clock and reject fresh telemetry "
            "(roborev 14949 finding 1)",
        )

    def test_out_of_order_gating_is_per_kind(self):
        # roborev 14949 finding 2: a feed stamped a few seconds behind
        # another kind's must still be accepted; only a reading behind
        # its own kind's history is regressive.
        clock = FakeClock(T0)
        store = make_store(clock)
        first = store.ingest(reading(SOC, 55.0, T0))
        self.assertTrue(first.accepted)
        lagging = store.ingest(reading(PRICE, 0.38, T0 - timedelta(seconds=2)))
        self.assertTrue(
            lagging.accepted,
            "out-of-order gating must compare against the reading's own "
            "kind history, not the global max watermark "
            "(roborev 14949 finding 2)",
        )
        regressive = store.ingest(
            reading(PRICE, 0.35, T0 - timedelta(seconds=3))
        )
        self.assertFalse(
            regressive.accepted,
            "same-kind regressive timestamps are still rejected",
        )


class AeacSnapshotContract(unittest.TestCase):
    """Layer 2: coherent local snapshot with explicit fail-safe flags."""

    def ingest_all_critical_fresh(self, store, at):
        state = require_aeac("state")
        for kind in state.CRITICAL_KINDS:
            value = 55.0 if kind == SOC else (0.38 if kind == PRICE else 1000.0)
            self.assertTrue(store.ingest(reading(kind, value, at)).accepted)

    def test_snapshot_as_of_clock(self):
        clock = FakeClock(T0)
        store = make_store(clock)
        clock.advance(120)
        self.assertEqual(store.snapshot().as_of, clock.now)

    def test_fail_safe_when_critical_never_seen(self):
        store = make_store(FakeClock(T0))
        snapshot = store.snapshot()
        self.assertTrue(
            snapshot.fail_safe,
            "a critical kind that never arrived is stale: fail-safe",
        )

    def test_fail_safe_when_critical_goes_stale(self):
        clock = FakeClock(T0)
        store = make_store(clock, ttl_seconds=300.0)
        self.ingest_all_critical_fresh(store, T0)
        self.assertFalse(store.snapshot().fail_safe)
        clock.advance(301)
        self.assertTrue(
            store.snapshot().fail_safe,
            "TTL expiry on a critical source must set fail-safe",
        )

    def test_no_fail_safe_when_critical_fresh(self):
        store = make_store(FakeClock(T0), ttl_seconds=300.0)
        self.ingest_all_critical_fresh(store, T0)
        self.assertFalse(store.snapshot().fail_safe)

    def test_partial_snapshot_tolerates_missing_non_critical(self):
        state = require_aeac("state")
        non_critical = [
            k for k in (SOLAR, SOC, PRICE) if k not in state.CRITICAL_KINDS
        ]
        if not non_critical:
            self.skipTest("all V1 kinds are critical; partial case is vacuous")
        store = make_store(FakeClock(T0), ttl_seconds=300.0)
        self.ingest_all_critical_fresh(store, T0)  # one non-critical absent
        self.assertFalse(
            store.snapshot().fail_safe,
            "absent non-critical telemetry must not trigger fail-safe",
        )

    def test_malformed_critical_then_fail_safe(self):
        clock = FakeClock(T0)
        store = make_store(clock, ttl_seconds=300.0)
        # A malformed critical reading is rejected outright...
        rejected = store.ingest(reading(SOC, 150.0, T0))
        self.assertFalse(rejected.accepted)
        # ...so the critical source stays unseen and the snapshot fails safe.
        self.assertTrue(store.snapshot().fail_safe)

    def test_snapshot_provenance_preserved(self):
        clock = FakeClock(T0)
        store = make_store(clock, ttl_seconds=300.0)
        expected = reading(SOC, 55.0, T0, source="enphase_iq_gateway")
        store.ingest(expected)
        snapshot = store.snapshot()
        kept = snapshot.readings[SOC]
        self.assertEqual(kept.source, "enphase_iq_gateway")
        self.assertEqual(kept.timestamp, T0)
        self.assertEqual(kept.value, 55.0)

    def test_snapshot_shape(self):
        state = require_aeac("state")
        snapshot_cls = getattr(state, "StateSnapshot", None)
        self.assertIsNotNone(snapshot_cls, "aeac.state.StateSnapshot missing")
        names = {f.name for f in fields(snapshot_cls)}
        for required in ("readings", "watermark", "fail_safe", "as_of"):
            self.assertIn(
                required, names, "StateSnapshot must pin %r" % required
            )

    def test_ingest_result_shape(self):
        state = require_aeac("state")
        result_cls = getattr(state, "IngestResult", None)
        self.assertIsNotNone(result_cls, "aeac.state.IngestResult missing")
        names = {f.name for f in fields(result_cls)}
        self.assertEqual(names, {"accepted", "reason"})


if __name__ == "__main__":
    unittest.main()
