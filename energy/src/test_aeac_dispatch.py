"""AEAC dispatcher tests (tests-first).

Pins Layer 6 of the design spec: the Command & Configuration
Dispatcher.  V1 shape per the capability audit
(.workgraph/planforge/20260621-175434/enphase-capability-audit.md):
dispatch is simulator/no-op ONLY — no live endpoint may be called, no
network client exists, and the capability map (fake in these tests,
audit-derived in production wiring) decides what is dispatchable.

These tests are EXPECTED TO FAIL until aeac-12-dispatch-implementation
lands energy/src/aeac/dispatch/.  All clocks are fake; nothing here
touches the network or any live system.
"""

import os
import sys
import unittest
from datetime import datetime, timedelta, timezone

SRC_DIR = os.path.dirname(os.path.abspath(__file__))
AEAC_DIR = os.path.join(SRC_DIR, "aeac")
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

T0 = datetime(2026, 6, 21, 12, 0, 0, tzinfo=timezone.utc)


def require_aeac(submodule):
    """Import aeac.<submodule> or fail with the missing-contract message."""
    import importlib

    try:
        return importlib.import_module("aeac." + submodule)
    except ImportError as exc:
        raise AssertionError(
            "AEAC contract missing: aeac.%s is not implemented yet. "
            "This failure is expected before aeac-12-dispatch-"
            "implementation lands energy/src/aeac/dispatch/ "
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


def make_dispatcher(clock, capabilities=("set_min_soc", "set_max_soc", "set_mode"), ttl=300.0):
    dispatch = require_aeac("dispatch")
    return dispatch.Dispatcher(
        clock=clock, capabilities=frozenset(capabilities), command_ttl_seconds=ttl
    )


def make_intent(kind="set_min_soc", value=30.0, command_id="cmd-0001", reason="test"):
    contracts = require_aeac("contracts")
    return contracts.CommandIntent(
        kind=kind, value=value, command_id=command_id, reason=reason
    )


class AeacDispatchResultContract(unittest.TestCase):
    """Results are structured and auditable."""

    def test_result_shape(self):
        from dataclasses import fields

        dispatch = require_aeac("dispatch")
        result_cls = getattr(dispatch, "DispatchResult", None)
        self.assertIsNotNone(result_cls, "aeac.dispatch.DispatchResult missing")
        names = {f.name for f in fields(result_cls)}
        self.assertEqual(names, {"dispatched", "reason"})


class AeacDispatchIdempotencyContract(unittest.TestCase):
    """command_id dedupe: no id ever dispatches (or replays) twice."""

    def setUp(self):
        self.clock = FakeClock(T0)
        self.dispatcher = make_dispatcher(self.clock)

    def test_supported_intent_dispatches(self):
        result = self.dispatcher.dispatch(make_intent(), issued_at=T0)
        self.assertTrue(result.dispatched)
        self.assertTrue(result.reason)

    def test_duplicate_command_id_refused(self):
        self.dispatcher.dispatch(make_intent(), issued_at=T0)
        second = self.dispatcher.dispatch(make_intent(), issued_at=T0)
        self.assertFalse(second.dispatched)

    def test_conflicting_duplicate_refused(self):
        first = self.dispatcher.dispatch(
            make_intent(command_id="cmd-x", value=30.0), issued_at=T0
        )
        self.assertTrue(first.dispatched)
        conflict = self.dispatcher.dispatch(
            make_intent(command_id="cmd-x", value=90.0), issued_at=T0
        )
        self.assertFalse(conflict.dispatched, "conflicting payload must not dispatch")
        replay = self.dispatcher.dispatch(
            make_intent(command_id="cmd-x", value=30.0), issued_at=T0
        )
        self.assertFalse(
            replay.dispatched, "the original id is consumed; no replays"
        )

    def test_refused_command_still_consumes_its_id(self):
        expired = self.dispatcher.dispatch(
            make_intent(command_id="cmd-old"), issued_at=T0 - timedelta(seconds=301)
        )
        self.assertFalse(expired.dispatched)
        retry = self.dispatcher.dispatch(
            make_intent(command_id="cmd-old"), issued_at=T0
        )
        self.assertFalse(
            retry.dispatched,
            "a refused command's id is burned: retrying it in time is a replay",
        )


class AeacDispatchExpiryContract(unittest.TestCase):
    """Stale commands are refused; fresh ones go through."""

    def setUp(self):
        self.clock = FakeClock(T0)
        self.dispatcher = make_dispatcher(self.clock, ttl=300.0)

    def test_expired_command_refused(self):
        result = self.dispatcher.dispatch(
            make_intent(), issued_at=T0 - timedelta(seconds=301)
        )
        self.assertFalse(result.dispatched)
        self.assertTrue(result.reason)

    def test_fresh_command_dispatches(self):
        result = self.dispatcher.dispatch(
            make_intent(), issued_at=T0 - timedelta(seconds=299)
        )
        self.assertTrue(result.dispatched)


class AeacDispatchCapabilityContract(unittest.TestCase):
    """Only audit-supported configuration intents are dispatchable."""

    def setUp(self):
        self.clock = FakeClock(T0)

    def test_raw_switching_refused(self):
        dispatcher = make_dispatcher(self.clock)
        result = dispatcher.dispatch(
            make_intent(kind="raw_relay_switch", value=1.0), issued_at=T0
        )
        self.assertFalse(result.dispatched)

    def test_reduced_capability_map_refuses_set_mode(self):
        dispatcher = make_dispatcher(self.clock, capabilities=("set_min_soc",))
        result = self.dispatcher_result = dispatcher.dispatch(
            make_intent(kind="set_mode", value="discharge"), issued_at=T0
        )
        self.assertFalse(result.dispatched)

    def test_empty_capability_map_refuses_everything(self):
        """The audit's 'no writes supported' case: nothing crashes,
        everything is refused."""
        dispatcher = make_dispatcher(self.clock, capabilities=())
        result = dispatcher.dispatch(make_intent(), issued_at=T0)
        self.assertFalse(result.dispatched)

    def test_fail_safe_intent_dispatches(self):
        rules = require_aeac("rules")
        dispatcher = make_dispatcher(self.clock)
        result = dispatcher.dispatch(
            make_intent(kind="set_mode", value=rules.SAFE_MODE, reason="fail-safe"),
            issued_at=T0,
        )
        self.assertTrue(
            result.dispatched,
            "the protection mode must be dispatchable in V1",
        )


class AeacNoLiveEndpointContract(unittest.TestCase):
    """V1 dispatch is simulator/no-op: no network exists anywhere in aeac."""

    def test_no_network_imports_in_aeac_sources(self):
        require_aeac("dispatch")  # package must exist for the scan
        banned = ("requests", "urllib", "socket", "http.client", "aiohttp")
        scanned = 0
        for root, _dirs, files in os.walk(AEAC_DIR):
            if "__pycache__" in root:
                continue
            for name in sorted(files):
                if not name.endswith(".py"):
                    continue
                path = os.path.join(root, name)
                scanned += 1
                with open(path, "r", encoding="utf-8") as handle:
                    text = handle.read()
                for module_name in banned:
                    for pattern in (
                        "import %s" % module_name,
                        "from %s" % module_name,
                    ):
                        self.assertNotIn(
                            pattern,
                            text,
                            "%s imports network module %r — V1 dispatch "
                            "must make no live endpoint calls"
                            % (path, module_name),
                        )
        self.assertGreater(scanned, 0, "the aeac package must exist to scan")


if __name__ == "__main__":
    unittest.main()
