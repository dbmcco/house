# AEAC review-gate closeout

**Task:** aeac-16-review-gate (executed 2026-12-24 under mgmt row
wg-experiments-house-aeac-16-review-gate, doer avery).
**Scope reviewed:** the full AEAC chain (house ffde8e8..b3e4a3a, 14
commits: contract/state/conditioning/rule/adaptive/dispatch tests and
implementations, integration composition, simulator narrow repair,
scope cleanup), against the five focus areas named by the contract:
Enphase endpoint overclaims, fail-safe behavior, oscillation
prevention, command safety, module boundaries.

## Roborev

- Daemon: **available and healthy** (v0.75.0, uptime 259h, 4/4
  workers, database healthy) — checked at gate time.
- Review requested for the chain's composition commit 1db21db:
  **enqueued as job 15030** (a duplicate from a timed-out --wait run
  landed as 15015; an unrelated pre-existing 15004 also targets the
  same commit).
- **Result: NOT completed within this row's window.** The daemon's
  queue showed zero progress over ~15 minutes of bounded polling
  (51+ jobs queued, 4 workers occupied; three same-repo reviews ahead
  of this one, unchanged across every poll). This is recorded as the
  truthful state — neither a result nor an unavailability.
- **Collection instruction:** before the aeac-17 handoff is treated
  as final (or at checker judgment), collect the result with
  `roborev job show 15030`. If that review surfaces a high-severity
  finding, the handoff re-opens per this gate's acceptance.

## Adversarial review (bounded: one round, five focus areas)

Round 1 run 2026-12-24 by avery against the chain head. Bounded to the
contract's five areas; stopped after round 1 because no high-severity
finding remained (the contract allows two rounds; the second was not
needed).

### Findings by focus area

1. **Enphase endpoint overclaims — PASS.** No network code exists in
   aeac (import scans + permanent test pin); the dispatcher is a
   recorded no-op; the capability map is injected with its source
   named as the audit artifact; no claim anywhere asserts live
   Enphase control.

2. **Fail-safe behavior — PASS, one advisory.** Fail-safe is
   structural: stale or missing critical telemetry short-circuits
   every rule including user overrides (pinned by tests at the state,
   rules, and integration layers); recovery returns to economic
   control with a fresh dispatch. **Advisory A2:** the fail-safe
   intent assumes set_mode is in the injected capability map; a map
   without set_mode refuses the protection intent — safe (refusal is
   inaction) but the intent would be recorded-only, never dispatched.
   Follow-up owner: the production capability-wiring task (must
   include set_mode). Not high-severity: V1 dispatch is no-op by
   design.

3. **Oscillation prevention — PASS, one advisory (the top one).**
   All three anti-oscillation mechanisms are built and pinned:
   hysteresis bands with in-band holds, per-kind dwell that never
   resets on rejection, pipeline-level suppression of identical
   decisions, and the adaptive dwell tuner (monotonic, capped).
   **Advisory A1:** the rule engine arbitrates on RAW snapshot
   values (pinned by the aeac-08 tests), so an SoC hovering at the
   reserve floor while price oscillates can mint alternating
   reserve/economic intents; the conditioning layer — the design's
   Layer-3 guard — is built and fed at the integration seam but its
   levels are not yet consumed by the rules (recorded in the
   aeac-yagni-cleanup artifact). No physical oscillation is reachable
   in V1 (dispatch is a recorded no-op), so this is advisory for V1 —
   but it **blocks any future real-dispatch wiring** until the
   reserve rule consumes the conditioned SoC level. Follow-up owner:
   the real-dispatch wiring task (which is already blocked on the
   core/bus prototype shadowing).

4. **Command safety — PASS, one advisory.** The dispatcher is
   capability-gated, idempotent (command ids burned even on refused
   attempts — replays and conflicting duplicates refused, pinned),
   expiry-gated, fully audit-logged, and network-free. **Advisory
   A3:** `issued_at` is caller-attested; the only V1 caller (the
   integration Controller) shares the pipeline clock, so this is
   sound today, but production wiring should mint issued_at inside
   the dispatcher rather than accept it. Follow-up owner: the
   real-dispatch wiring task.

5. **Module boundaries — PASS.** No property/finance/core imports
   anywhere in aeac; persistence declared energy-local; instance
   isolation pinned; no bus anywhere in the controller (the
   subscriber-leak edge made structural). Verified by the aeac-15
   scans and permanently by the contract tests.

### Severity summary

- High-severity findings: **none** (round 1). Nothing blocks handoff
  on this review's own findings.
- Advisory findings: **three** (A1, A2, A3), each recorded above with
  its concrete fix path and follow-up owner. All three cluster on the
  same future milestone — real dispatch wiring — which is itself
  gated by the core/bus prototype shadowing recorded in the cleanup
  artifact.

## Verdict of this gate

Proceed to handoff (aeac-17): the adversarial review is clean of
high-severity findings, and the roborev result — pending at enqueue —
should be collected as instructed above before the handoff is treated
as final.
