"""End-to-end AEAC harness: the composed Guarded Decision Cycle.

Replaces the original prototype script (which wired the pre-AEAC
EnergyController to EnergySimulator over the prototype bus and called
simulator.run — a path broken by undefined names and the core/bus
shadowing; it could not run).  This harness is deterministic: a fake
clock, scripted telemetry, no sleeps, no randomness, no bus, and no
real hardware — the command sink is the V1 no-op dispatcher.

Expected to FAIL until aeac-14-integration-implementation lands
energy/src/aeac/integration/ — that failure is the tests-first state.

Run: python3 energy/src/integration_test.py  (exit code 0 = pass)
"""

import sys
from datetime import datetime, timedelta, timezone

from aeac.integration import Controller

T0 = datetime(2026, 6, 21, 12, 0, 0, tzinfo=timezone.utc)


class FakeClock:
    def __init__(self, start):
        self.now = start

    def __call__(self):
        return self.now

    def advance(self, seconds):
        self.now = self.now + timedelta(seconds=seconds)


def check(label, condition):
    status = "PASS" if condition else "FAIL"
    print("[%s] %s" % (status, label))
    return condition


def main():
    clock = FakeClock(T0)
    controller = Controller(clock=clock)
    ok = True

    # 1. Healthy economic cycle: fresh criticals, high price.
    controller.handle_reading("battery_soc", 55.0, T0)
    controller.handle_reading("grid_price", 0.40, T0)
    result = controller.tick()
    ok &= check(
        "economic intent dispatched",
        result is not None and result.dispatched
        and controller.last_intent.kind == "set_mode",
    )

    # 2. Bouncing prevention: the same decision does not re-dispatch.
    controller.handle_reading("grid_price", 0.20, clock())
    controller.tick()
    controller.handle_reading("grid_price", 0.40, clock())
    again = controller.tick()
    ok &= check(
        "identical decision not re-dispatched",
        again is None and controller.dispatch_count == 1,
    )

    # 3. Stale telemetry fail-safe.
    clock.advance(301)
    stale = controller.tick()
    ok &= check(
        "stale telemetry fails safe",
        stale is not None and stale.dispatched
        and controller.last_intent.value == "preserve_reserve",
    )

    # 4. Weather stays out of the control path.
    weather = controller.handle_reading("weather", 0.5, clock())
    ok &= check("weather is monitoring-only", not weather.accepted)

    print("--- AEAC integration harness: %s ---" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
