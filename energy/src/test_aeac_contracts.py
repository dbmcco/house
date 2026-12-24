"""AEAC contract and module-boundary tests (tests-first).

Pins the public contracts of the Adaptive Enphase Autonomous Controller
before layer implementation begins.  Design spec:
docs/superpowers/specs/2026-06-21-aeac-design.md
Upstream capability gate (V1 dispatch is simulator/no-op only):
.workgraph/planforge/20260621-175434/enphase-capability-audit.md

These tests are EXPECTED TO FAIL until the aeac package and its
contracts exist.  That failing state is the deliverable of
aeac-02-contract-tests; the implementation tasks (aeac-04 state,
aeac-06 conditioning, aeac-08 rules, aeac-10 adaptive, aeac-14
integration) make them pass.  Existing prototype files are not
modified by this task.
"""

import dataclasses
import importlib
import importlib.util
import os
import sys
import unittest
from datetime import datetime, timezone

SRC_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.realpath(os.path.join(SRC_DIR, "..", ".."))
AEAC_DIR = os.path.join(SRC_DIR, "aeac")
AEINT_DIR = os.path.join(SRC_DIR, "aeint")  # typo guard: must never exist
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)


def require_aeac(submodule):
    """Import aeac.<submodule> or fail with the missing-contract message."""
    try:
        return importlib.import_module("aeac." + submodule)
    except ImportError as exc:
        raise AssertionError(
            "AEAC contract missing: aeac.%s is not implemented yet. "
            "This failure is expected before the aeac-04/06/08/10/14 "
            "implementation tasks land (tests-first)." % submodule
        ) from exc


def load_proto_bus():
    """Load core/bus/proto_bus.py by path.

    core/bus.py (an older prototype) shadows the core/bus/ package for
    normal imports, so 'from core.bus.proto_bus import ...' does not
    resolve under unittest discovery.  Loading by file path pins the
    ProtoBus contract without depending on that resolution and without
    altering either prototype.
    """
    path = os.path.join(REPO_ROOT, "core", "bus", "proto_bus.py")
    spec = importlib.util.spec_from_file_location("proto_bus_contract", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def aeac_source_files():
    """Yield the .py sources of the aeac package."""
    for root, _dirs, files in os.walk(AEAC_DIR):
        if "__pycache__" in root:
            continue
        for name in sorted(files):
            if name.endswith(".py"):
                yield os.path.join(root, name)


class AeacPathContract(unittest.TestCase):
    """The controller lives at energy/src/aeac; aeint is a rejected typo."""

    def test_aeac_path_exists(self):
        self.assertTrue(
            os.path.isdir(AEAC_DIR),
            "energy/src/aeac package directory is missing; the controller "
            "must live at energy/src/aeac",
        )
        self.assertTrue(
            os.path.isfile(os.path.join(AEAC_DIR, "__init__.py")),
            "energy/src/aeac must be an importable package "
            "(__init__.py missing)",
        )

    def test_aeint_typo_path_rejected(self):
        self.assertFalse(
            os.path.exists(AEINT_DIR),
            "energy/src/aeint exists; this is a typo of energy/src/aeac "
            "and must not be created",
        )
        with self.assertRaises(ImportError):
            importlib.import_module("aeint")


class AeacCommandIntentContract(unittest.TestCase):
    """Layer 6: intents are idempotent config updates with provenance."""

    def test_intent_shape(self):
        contracts = require_aeac("contracts")
        intent_cls = getattr(contracts, "CommandIntent", None)
        self.assertIsNotNone(
            intent_cls, "aeac.contracts.CommandIntent is missing"
        )
        fields = {f.name for f in dataclasses.fields(intent_cls)}
        self.assertEqual(
            fields,
            {"kind", "value", "command_id", "reason"},
            "CommandIntent must pin exactly the contract fields "
            "kind/value/command_id/reason",
        )

    def test_intent_requires_all_fields(self):
        contracts = require_aeac("contracts")
        with self.assertRaises(TypeError):
            contracts.CommandIntent(kind="set_min_soc")  # missing fields

    def test_intent_provenance_fields(self):
        contracts = require_aeac("contracts")
        intent = contracts.CommandIntent(
            kind="set_min_soc",
            value=30,
            command_id="cmd-0001",
            reason="peak price window",
        )
        self.assertTrue(intent.command_id)
        self.assertTrue(intent.reason)

    def test_supported_intents_are_gateway_config_only(self):
        contracts = require_aeac("contracts")
        supported = getattr(contracts, "SUPPORTED_INTENTS", None)
        self.assertIsNotNone(
            supported, "aeac.contracts.SUPPORTED_INTENTS is missing"
        )
        supported = set(supported)
        self.assertTrue(
            supported.issubset({"set_min_soc", "set_max_soc", "set_mode"}),
            "V1 may only target gateway configuration intents, got %s"
            % sorted(supported),
        )
        for forbidden in ("nest", "thermostat", "evse_charge", "homekit"):
            self.assertNotIn(
                forbidden,
                supported,
                "external IoT control intent %r must not exist in V1"
                % forbidden,
            )


class AeacTelemetryContract(unittest.TestCase):
    """Layer 1: telemetry inputs carry provenance (source + timestamp).

    Monotonicity and TTL behaviour are pinned by the aeac-03 state
    tests; this contract pins only the input shape.
    """

    def test_reading_shape(self):
        contracts = require_aeac("contracts")
        reading_cls = getattr(contracts, "TelemetryReading", None)
        self.assertIsNotNone(
            reading_cls, "aeac.contracts.TelemetryReading is missing"
        )
        fields = {f.name for f in dataclasses.fields(reading_cls)}
        self.assertEqual(
            fields,
            {"source", "kind", "value", "timestamp"},
            "TelemetryReading must pin exactly the contract fields "
            "source/kind/value/timestamp",
        )

    def test_reading_provenance(self):
        contracts = require_aeac("contracts")
        reading = contracts.TelemetryReading(
            source="enphase_iq_gateway",
            kind="grid_price",
            value=0.38,
            timestamp=datetime(2026, 6, 21, tzinfo=timezone.utc),
        )
        self.assertEqual(reading.source, "enphase_iq_gateway")
        self.assertIsInstance(reading.timestamp, datetime)


class AeacPersistenceBoundaryContract(unittest.TestCase):
    """Layer 2: state persistence is energy-local; the bus is transient."""

    def test_persistence_dir_is_energy_local(self):
        contracts = require_aeac("contracts")
        persistence_dir = getattr(contracts, "PERSISTENCE_DIR", None)
        self.assertTrue(
            persistence_dir,
            "aeac.contracts.PERSISTENCE_DIR must be declared so state "
            "persistence is pinned to a module-local directory",
        )
        resolved = os.path.realpath(str(persistence_dir))
        aeac_real = os.path.realpath(AEAC_DIR)
        self.assertTrue(
            resolved.startswith(aeac_real + os.sep),
            "state persistence must stay inside energy/src/aeac, got %s"
            % resolved,
        )

    def test_event_bus_stays_transient(self):
        module = load_proto_bus()
        bus = module.ProtoBus()
        seen = []
        bus.subscribe(object, seen.append)
        bus.emit(object())
        for attr in ("events", "history", "log"):
            self.assertFalse(
                hasattr(bus, attr),
                "the event bus must remain transient; attribute %r "
                "looks like stored event state" % attr,
            )
        self.assertEqual(len(seen), 1)

    def test_no_property_or_finance_imports(self):
        require_aeac("contracts")  # package must exist for the scan
        for path in aeac_source_files():
            with open(path, "r", encoding="utf-8") as handle:
                text = handle.read()
            for banned in ("property", "finance"):
                for pattern in ("import %s" % banned, "from %s" % banned):
                    self.assertNotIn(
                        pattern,
                        text,
                        "%s must not import %r: %s" % (path, banned, pattern),
                    )

    def test_no_core_domain_logic_in_aeac(self):
        require_aeac("contracts")  # package must exist for the scan
        for path in aeac_source_files():
            with open(path, "r", encoding="utf-8") as handle:
                text = handle.read()
            for line in text.splitlines():
                stripped = line.strip()
                if stripped.startswith("from core.") or stripped.startswith(
                    "import core."
                ):
                    self.assertTrue(
                        stripped.startswith("from core.bus")
                        or stripped.startswith("import core.bus"),
                        "%s reaches into core beyond the transient bus: %s"
                        % (path, stripped),
                    )
            for owned_by_core in ("class ProtoBus", "class Bus("):
                self.assertNotIn(
                    owned_by_core,
                    text,
                    "%s defines event routing (%s); routing is owned by "
                    "core, not aeac" % (path, owned_by_core),
                )


if __name__ == "__main__":
    unittest.main()
