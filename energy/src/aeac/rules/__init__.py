"""AEAC rule engine: prioritized arbitration into command intents.

Implements Layer 4 of the design spec.  Rules are evaluated in one
fixed order (RULE_ORDER, highest priority first) and the first rule
that fires wins — a deterministic arbitration with no weights to
mis-tune.  Outputs are ALWAYS command intents carrying a fresh
command_id and a reason; this module makes no hardware or gateway
calls of any kind (V1 dispatch is simulator/no-op per the capability
audit).

Safety properties, structural:
- fail-safe (stale/missing critical telemetry) is checked first and
  short-circuits everything, including user overrides;
- an override that would set min_soc below the reserve floor is
  refused outright and never partially honored;
- economic optimization sits last and cannot be reached while any
  higher rule fires.

Pinned by energy/src/test_aeac_rules.py.
"""

import uuid
from typing import Optional, Union

from aeac.contracts import CommandIntent
from aeac.state import StateSnapshot

RULE_HARDWARE_SAFETY = "hardware_safety"
RULE_BATTERY_RESERVE = "battery_reserve"
RULE_USER_OVERRIDE = "user_override"
RULE_ECONOMIC = "economic_optimization"

# Strict priority order; positions are distinct by construction.
RULE_ORDER = (
    RULE_HARDWARE_SAFETY,
    RULE_BATTERY_RESERVE,
    RULE_USER_OVERRIDE,
    RULE_ECONOMIC,
)

SAFE_MODE = "preserve_reserve"
ECONOMIC_MODE = "discharge"

SOC_KIND = "battery_soc"
PRICE_KIND = "grid_price"


class RuleEngine:
    """Evaluates one snapshot through the priority ladder."""

    def __init__(
        self,
        reserve_floor_soc: float,
        economic_price_entry: float,
    ):
        self._reserve_floor_soc = reserve_floor_soc
        self._economic_price_entry = economic_price_entry

    def evaluate(
        self,
        snapshot: StateSnapshot,
        override: Optional[CommandIntent] = None,
    ) -> Optional[CommandIntent]:
        """Return the winning intent, or None when no rule fires."""
        for rule in RULE_ORDER:
            intent = self._evaluate_rule(rule, snapshot, override)
            if intent is not None:
                return intent
        return None

    def _evaluate_rule(
        self,
        rule: str,
        snapshot: StateSnapshot,
        override: Optional[CommandIntent],
    ) -> Optional[CommandIntent]:
        if rule == RULE_HARDWARE_SAFETY:
            if snapshot.fail_safe:
                return self._intent(
                    "set_mode",
                    SAFE_MODE,
                    "critical telemetry stale or missing: "
                    "preserve reserve, halt discharge",
                )
            return None

        if rule == RULE_BATTERY_RESERVE:
            soc = snapshot.readings.get(SOC_KIND)
            if soc is not None and soc.value < self._reserve_floor_soc:
                return self._intent(
                    "set_min_soc",
                    self._reserve_floor_soc,
                    "battery SoC %r below reserve floor %r"
                    % (soc.value, self._reserve_floor_soc),
                )
            return None

        if rule == RULE_USER_OVERRIDE:
            if override is None:
                return None
            if self._override_unsafe(override):
                return None  # refused; never partially honored
            return CommandIntent(
                kind=override.kind,
                value=override.value,
                command_id=self._mint_command_id(),
                reason="user override: %s" % override.reason,
            )

        if rule == RULE_ECONOMIC:
            price = snapshot.readings.get(PRICE_KIND)
            if (
                price is not None
                and price.value >= self._economic_price_entry
            ):
                return self._intent(
                    "set_mode",
                    ECONOMIC_MODE,
                    "grid price %r at or above economic entry %r"
                    % (price.value, self._economic_price_entry),
                )
            return None

        return None  # unknown rule names never fire

    def _override_unsafe(self, override: CommandIntent) -> bool:
        """An override may not push the reserve floor below safety."""
        if override.kind == "set_min_soc":
            if override.value < self._reserve_floor_soc:
                return True
        return False

    def _intent(
        self, kind: str, value: Union[float, str], reason: str
    ) -> CommandIntent:
        return CommandIntent(
            kind=kind,
            value=value,
            command_id=self._mint_command_id(),
            reason=reason,
        )

    @staticmethod
    def _mint_command_id() -> str:
        return "cmd-" + uuid.uuid4().hex[:12]
