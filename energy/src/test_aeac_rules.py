"""AEAC rule-arbitration tests (tests-first).

Pins Layer 4 of the design spec: the prioritized rule engine whose
winner becomes a command intent (never a direct hardware write).
Priority hierarchy, design §3.4:
  1. Hardware Safety (Critical)   — fail-safe wins over everything
  2. Battery Reserve/Health        — beats override when the override
                                      would violate the reserve floor
  3. User Overrides (Manual)       — beats economic optimization when
                                      safe
  4. Economic Optimization (Optimal)

These tests are EXPECTED TO FAIL until aeac-08-rule-implementation
lands energy/src/aeac/rules/.  Snapshots are built with the real
aeac.state.StateStore and aeac.contracts.TelemetryReading, so the
layers are proven to compose.  All clocks are fake.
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


def require_aeac(submodule):
    """Import aeac.<submodule> or fail with the missing-contract message."""
    import importlib

    try:
        return importlib.import_module("aeac." + submodule)
    except ImportError as exc:
        raise AssertionError(
            "AEAC contract missing: aeac.%s is not implemented yet. "
            "This failure is expected before aeac-08-rule-implementation "
            "lands energy/src/aeac/rules/ (tests-first)." % submodule
        ) from exc


class FakeClock:
    """Deterministic clock: fixed start, advanced by the test."""

    def __init__(self, start):
        self.now = start

    def __call__(self):
        return self.now

    def advance(self, seconds):
        self.now = self.now + timedelta(seconds=seconds)


def make_snapshot(soc=None, price=None, age_seconds=10, ttl_seconds=300.0):
    """Build a real StateStore snapshot from the given telemetry."""
    contracts = require_aeac("contracts")
    state = require_aeac("state")
    clock = FakeClock(T0)
    store = state.StateStore(clock=clock, ttl_seconds=ttl_seconds)
    at = T0 - timedelta(seconds=age_seconds)
    if soc is not None:
        assert store.ingest(
            contracts.TelemetryReading(
                source="enphase_iq_gateway", kind=SOC, value=soc, timestamp=at
            )
        ).accepted
    if price is not None:
        assert store.ingest(
            contracts.TelemetryReading(
                source="enphase_iq_gateway",
                kind=PRICE,
                value=price,
                timestamp=at,
            )
        ).accepted
    return store, clock, store.snapshot()


def make_engine(reserve_floor_soc=25.0, economic_price_entry=0.38):
    rules = require_aeac("rules")
    return rules.RuleEngine(
        reserve_floor_soc=reserve_floor_soc,
        economic_price_entry=economic_price_entry,
    )


def make_override(kind="set_min_soc", value=10.0, reason="user asked"):
    contracts = require_aeac("contracts")
    return contracts.CommandIntent(
        kind=kind, value=value, command_id="user-0001", reason=reason
    )


class AeacRuleOrderContract(unittest.TestCase):
    """The four rules sit in one explicit, strict priority order."""

    def test_rule_order_declared(self):
        rules = require_aeac("rules")
        order = getattr(rules, "RULE_ORDER", None)
        self.assertIsNotNone(rules.RULE_ORDER, "aeac.rules.RULE_ORDER missing")
        self.assertEqual(
            tuple(order),
            (
                rules.RULE_HARDWARE_SAFETY,
                rules.RULE_BATTERY_RESERVE,
                rules.RULE_USER_OVERRIDE,
                rules.RULE_ECONOMIC,
            ),
            "priority order must be safety > reserve > override > economic",
        )
        self.assertEqual(
            len(set(order)), 4, "every priority position is distinct"
        )


class AeacFailSafeArbitration(unittest.TestCase):
    """Hardware safety wins on stale critical inputs, over everything."""

    def test_stale_critical_beats_override_and_economic(self):
        # Fresh criticals first, then the clock runs them stale.
        store, clock, _ = make_snapshot(soc=55.0, price=0.40)
        engine = make_engine()
        clock.advance(301)  # both criticals past TTL -> fail-safe
        intent = engine.evaluate(
            store.snapshot(), override=make_override("set_mode", "custom")
        )
        self.assertIsNotNone(intent)
        self.assertEqual(intent.kind, "set_mode")
        self.assertEqual(
            intent.value,
            require_aeac("rules").SAFE_MODE,
            "fail-safe must win over the override AND economic gain",
        )

    def test_fail_safe_intent_is_not_economic(self):
        store, clock, _ = make_snapshot(soc=55.0, price=0.40)
        engine = make_engine()
        clock.advance(301)
        intent = engine.evaluate(store.snapshot())
        rules = require_aeac("rules")
        self.assertNotEqual(
            intent.value, rules.ECONOMIC_MODE,
            "stale price must skip economic optimization entirely",
        )


class AeacReserveArbitration(unittest.TestCase):
    """Battery reserve beats override whenever the override is unsafe."""

    def test_reserve_rule_fires_below_floor(self):
        _store, _clock, snapshot = make_snapshot(soc=20.0, price=0.20)
        engine = make_engine(reserve_floor_soc=25.0)
        intent = engine.evaluate(snapshot)
        self.assertIsNotNone(intent)
        self.assertEqual(intent.kind, "set_min_soc")
        self.assertEqual(intent.value, 25.0)

    def test_reserve_beats_unsafe_override(self):
        _store, _clock, snapshot = make_snapshot(soc=20.0, price=0.20)
        engine = make_engine(reserve_floor_soc=25.0)
        intent = engine.evaluate(
            snapshot, override=make_override("set_min_soc", 10.0)
        )
        self.assertEqual(
            (intent.kind, intent.value),
            ("set_min_soc", 25.0),
            "the reserve intent must win over the unsafe override",
        )

    def test_unsafe_override_refused_even_when_reserve_fine(self):
        _store, _clock, snapshot = make_snapshot(soc=55.0, price=0.20)
        engine = make_engine(reserve_floor_soc=25.0)
        self.assertIsNone(
            engine.evaluate(
                snapshot, override=make_override("set_min_soc", 10.0)
            ),
            "an override below the floor is refused; nothing else fires",
        )

    def test_unsafe_override_refused_economic_takes_over(self):
        _store, _clock, snapshot = make_snapshot(soc=55.0, price=0.40)
        engine = make_engine(reserve_floor_soc=25.0)
        intent = engine.evaluate(
            snapshot, override=make_override("set_min_soc", 10.0)
        )
        self.assertEqual(
            intent.value,
            require_aeac("rules").ECONOMIC_MODE,
            "refused override falls through to the next safe rule",
        )


class AeacOverrideArbitration(unittest.TestCase):
    """A safe override wins over economic optimization, as itself."""

    def test_override_beats_economic_when_safe(self):
        _store, _clock, snapshot = make_snapshot(soc=55.0, price=0.40)
        engine = make_engine()
        intent = engine.evaluate(
            snapshot, override=make_override("set_max_soc", 80.0)
        )
        self.assertEqual(
            (intent.kind, intent.value),
            ("set_max_soc", 80.0),
            "the safe override is returned verbatim, not reinterpreted",
        )

    def test_economic_fires_when_no_higher_rule(self):
        _store, _clock, snapshot = make_snapshot(soc=55.0, price=0.40)
        engine = make_engine(economic_price_entry=0.38)
        intent = engine.evaluate(snapshot)
        self.assertIsNotNone(intent)
        self.assertEqual(intent.kind, "set_mode")
        self.assertEqual(intent.value, require_aeac("rules").ECONOMIC_MODE)

    def test_no_action_when_nothing_fires(self):
        _store, _clock, snapshot = make_snapshot(soc=55.0, price=0.20)
        engine = make_engine()
        self.assertIsNone(
            engine.evaluate(snapshot),
            "no rule fires: no action is the correct answer",
        )


class AeacIntentAuditContract(unittest.TestCase):
    """Every emitted intent carries full provenance and a fresh id."""

    def test_intent_has_provenance(self):
        _store, _clock, snapshot = make_snapshot(soc=20.0, price=0.20)
        engine = make_engine()
        intent = engine.evaluate(snapshot)
        self.assertTrue(intent.command_id)
        self.assertTrue(intent.reason)

    def test_command_ids_unique_per_evaluation(self):
        _store, _clock, snapshot = make_snapshot(soc=20.0, price=0.20)
        engine = make_engine()
        first = engine.evaluate(snapshot)
        second = engine.evaluate(snapshot)
        self.assertNotEqual(
            first.command_id, second.command_id,
            "each evaluation mints a fresh command_id for traceability",
        )


if __name__ == "__main__":
    unittest.main()
