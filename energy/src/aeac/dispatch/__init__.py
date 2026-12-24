"""AEAC command dispatcher: idempotent, expiring, capability-gated.

Implements Layer 6 of the design spec.  V1 per the capability audit
(.workgraph/planforge/20260621-175434/enphase-capability-audit.md):
dispatch is a recorded NO-OP — this module performs no live network
writes at all (stronger than the audit's gate, which would require
audited capability plus separate human approval before any live
write).  The capability map is injected by the caller: fake in tests,
audit-derived in production wiring.

Replay safety: a command_id is consumed by EVERY dispatch attempt —
refused commands burn their ids too, so retrying an expired or
refused command under the same id is a duplicate and is refused.

Pinned by energy/src/test_aeac_dispatch.py.
"""

from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Callable, Dict, FrozenSet, List, Optional, Union

from aeac.contracts import CommandIntent


@dataclass(frozen=True)
class DispatchResult:
    """Audit trail of one dispatch decision."""

    dispatched: bool
    reason: str


@dataclass(frozen=True)
class DispatchRecord:
    """What the dispatcher remembers about one attempted command."""

    command_id: str
    kind: str
    value: Union[float, str]
    reason: str
    capability_source: str
    issued_at: datetime
    dispatched: bool
    result_reason: str
    dispatched_at: Optional[datetime]


class Dispatcher:
    """Capability-gated, idempotent, no-op dispatcher (V1)."""

    def __init__(
        self,
        clock: Callable[[], datetime],
        capabilities: FrozenSet[str],
        command_ttl_seconds: float,
        capability_source: str = "enphase-capability-audit 2026-06-21",
    ):
        self._clock = clock
        self._capabilities = frozenset(capabilities)
        self._command_ttl_seconds = command_ttl_seconds
        self._capability_source = capability_source
        self._seen_command_ids: Dict[str, CommandIntent] = {}
        self.dispatch_log: List[DispatchRecord] = []

    def dispatch(
        self, intent: CommandIntent, issued_at: datetime
    ) -> DispatchResult:
        """Gate and record one intent; V1 dispatch is a recorded no-op."""
        now = self._clock()
        # Replay safety: every attempt consumes its id, refusals included.
        if intent.command_id in self._seen_command_ids:
            result = DispatchResult(
                False,
                "duplicate command_id %r (replayed or conflicting payload)"
                % intent.command_id,
            )
            self._record(intent, issued_at, result, now)
            return result
        self._seen_command_ids[intent.command_id] = intent

        if intent.kind not in self._capabilities:
            result = DispatchResult(
                False,
                "unsupported capability %r (allowed: %s)"
                % (intent.kind, sorted(self._capabilities)),
            )
            self._record(intent, issued_at, result, now)
            return result

        if (now - issued_at).total_seconds() > self._command_ttl_seconds:
            result = DispatchResult(
                False,
                "command expired: issued %rs ago, ttl %rs"
                % ((now - issued_at).total_seconds(), self._command_ttl_seconds),
            )
            self._record(intent, issued_at, result, now)
            return result

        result = DispatchResult(
            True,
            "recorded no-op dispatch of %r (V1 simulator; capability "
            "source: %s)" % (intent.kind, self._capability_source),
        )
        self._record(intent, issued_at, result, now)
        return result

    def _record(
        self,
        intent: CommandIntent,
        issued_at: datetime,
        result: DispatchResult,
        at: datetime,
    ) -> None:
        self.dispatch_log.append(
            DispatchRecord(
                command_id=intent.command_id,
                kind=intent.kind,
                value=intent.value,
                reason=intent.reason,
                capability_source=self._capability_source,
                issued_at=issued_at,
                dispatched=result.dispatched,
                result_reason=result.reason,
                dispatched_at=at if result.dispatched else None,
            )
        )
