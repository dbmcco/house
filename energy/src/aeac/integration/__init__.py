"""AEAC integration: the composed Guarded Decision Cycle.

Wires the implemented layers into one controller: telemetry ingestion
(aeac.state, with the conditioning levels kept current at the same
seam), rule arbitration (aeac.rules), and command consumption
(aeac.dispatch — the V1 no-op dispatcher; no real hardware, no bus,
no network).  Pinned by energy/src/test_aeac_integration.py and
exercised end to end by energy/src/integration_test.py.

Bouncing prevention, pipeline level: a tick whose winning intent is
identical (kind and value) to the last DISPATCHED intent does not
re-dispatch — repeated decisions mint exactly one command.

Conditioning note: aeac.conditioning is fed at the ingest seam so its
levels stay current for the adaptive layer's observer wiring, but the
V1 rule engine arbitrates on the raw StateSnapshot (pinned by the
aeac-08 tests), so no rule waits on a conditioned signal.
"""

from datetime import datetime
from typing import Callable, FrozenSet, Optional

from aeac.conditioning import (
    DIRECTION_ABOVE,
    DIRECTION_BELOW,
    HysteresisBand,
    SignalConditioner,
)
from aeac.contracts import SUPPORTED_INTENTS, CommandIntent, TelemetryReading
from aeac.dispatch import DispatchResult, Dispatcher
from aeac.rules import RuleEngine
from aeac.state import IngestResult, StateStore

SOC = "battery_soc"
PRICE = "grid_price"
SOLAR = "solar_production"

_DEFAULT_BANDS = {
    PRICE: HysteresisBand(entry=0.38, exit=0.32, direction=DIRECTION_ABOVE),
    SOC: HysteresisBand(entry=30.0, exit=35.0, direction=DIRECTION_BELOW),
    SOLAR: HysteresisBand(entry=4000.0, exit=2000.0, direction=DIRECTION_ABOVE),
}


class Controller:
    """One composed AEAC instance: ingest, decide, dispatch (no-op)."""

    def __init__(
        self,
        clock: Callable[[], datetime],
        ttl_seconds: float = 300.0,
        reserve_floor_soc: float = 25.0,
        economic_price_entry: float = 0.38,
        dwell_seconds: float = 60.0,
        command_ttl_seconds: float = 300.0,
        capabilities: FrozenSet[str] = SUPPORTED_INTENTS,
    ):
        self._clock = clock
        self.store = StateStore(
            clock=clock, ttl_seconds=ttl_seconds
        )
        self.conditioner = SignalConditioner(
            clock=clock, bands=dict(_DEFAULT_BANDS), dwell_seconds=dwell_seconds
        )
        self.rules = RuleEngine(
            reserve_floor_soc=reserve_floor_soc,
            economic_price_entry=economic_price_entry,
        )
        self.dispatcher = Dispatcher(
            clock=clock,
            capabilities=capabilities,
            command_ttl_seconds=command_ttl_seconds,
        )
        self.last_intent: Optional[CommandIntent] = None
        self.dispatch_count = 0

    def handle_reading(
        self,
        kind: str,
        # Corrected 2026-12-24 (roborev 15004): telemetry values are
        # floats only. The Union[float, str] was copied from
        # CommandIntent.value, where str carries set_mode names; here
        # it misled callers into expecting gateway-parsed strings.
        value: float,
        timestamp: datetime,
        source: str = "enphase_iq_gateway",
    ) -> IngestResult:
        """Ingest one telemetry reading; unknown kinds are refused."""
        reading = TelemetryReading(
            source=source, kind=kind, value=value, timestamp=timestamp
        )
        result = self.store.ingest(reading)
        if result.accepted:
            self.conditioner.update(kind, value)
        return result

    def tick(self) -> Optional[DispatchResult]:
        """Run one decision cycle; dispatch the winner unless unchanged."""
        intent = self.rules.evaluate(self.store.snapshot())
        if intent is None:
            return None
        if (
            self.last_intent is not None
            and intent.kind == self.last_intent.kind
            and intent.value == self.last_intent.value
        ):
            return None  # identical decision: no re-dispatch, no flap
        result = self.dispatcher.dispatch(
            intent, issued_at=self._clock()
        )
        if result.dispatched:
            self.last_intent = intent
            self.dispatch_count += 1
        return result
