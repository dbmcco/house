# AEAC final verification and handoff

**Task:** aeac-17-handoff (executed 2026-12-24 under mgmt row
wg-experiments-house-aeac-17-handoff, doer avery).
**Chain delivered:** experiments/house commits ffde8e8..(this commit):
contract tests, state tests+implementation, conditioning tests+implementation,
rule tests+implementation, adaptive tests+implementation, dispatch
tests+implementation, integration tests+implementation, simulator
narrow repair, scope cleanup, review gate, and this handoff.

## Final verification (run 2026-12-24, output as measured)

1. `python3 -m py_compile core/bus/proto_bus.py energy/src/*.py`
   **PASS** — clean compile, including the narrowly repaired
   simulator.
2. `python3 -m unittest discover -s energy/src -p '*test*.py'`
   **PASS with one explicitly recorded pre-existing error** — 97
   tests: 96 green, 1 error. The error is test_soc_event's
   `from core.bus.proto_bus import bus`, which fails because
   core/bus.py (an older prototype) shadows the core/bus/ package.
   Pre-dating this entire chain, outside every AEAC touch list,
   owner: core's prototype owner. All 96 implementable tests pass:
   contracts 12, state 25, conditioning 17, rules 12, adaptive 9,
   dispatch 12, integration 9.
3. `python3 energy/src/integration_test.py`
   **PASS** — all four harness checks pass, exit 0 (economic
   dispatch; identical decision not re-dispatched; stale telemetry
   fails safe; weather monitoring-only).

## Roborev (required by the contract)

Daemon healthy; review of the composition commit 1db21db enqueued as
**job 15030** at the review gate. **Still queued at handoff time** —
the daemon's queue showed no movement across every bounded poll
(review gate and this row). The adversarial review (review-closeout.md,
one bounded round, five focus areas) found **no high-severity
findings**; three advisories are recorded there with owners. The
roborev verdict remains collectible via `roborev job show 15030`; if
it surfaces high severity, the review gate re-opens per its
acceptance. This is recorded as the open item at handoff.

## Unsupported Enphase capabilities (from the capability audit,
2026-06-21 — the boundary this build respects)

- **No live writes of any kind are implemented.** V1 dispatch is a
  recorded no-op: no network code exists in the aeac package
  (permanently pinned by test_aeac_dispatch.py's source scan).
- The only plausibly documentable cloud write — battery settings via
  PUT /api/v4/systems/config/{id}/battery_settings — requires a
  Megawatt or Partner plan, owner authorization, an Encharge/IQ
  system, strict input validation, and read-before/read-after
  guards, and the audit holds it **not safe as an adaptive loop**.
  It is therefore NOT wired and not claimed.
- Raw switching, EVSE/OCPP configuration, VPP program enrollment,
  and activation management are out of scope for V1 and absent from
  the code.
- External IoT (Nest, HomeKit, and similar) is permanently refused:
  the intent allowlist is pinned to {set_min_soc, set_max_soc,
  set_mode} and tested against external-IoT kinds.

## Residual risks and future work

1. **core/bus.py shadows the core/bus/ package** (owner: core's
   prototype owner). Blocks: test_soc_event under discovery (the one
   remaining discover error), the simulator's run paths, and any bus
   listener wiring. Until resolved, AEAC stays bus-agnostic (the
   ingest seam) — by design, not accident.
2. **Advisory A1 (blocks real-dispatch wiring):** the rule engine
   arbitrates on raw snapshot values, so floor-hovering SoC with an
   oscillating price can mint alternating intents. The conditioning
   layer is built and fed at the integration seam but unconsumed.
   The reserve rule must consume the conditioned SoC level before
   any real dispatch is wired.
3. **Advisory A2:** production capability wiring must include
   set_mode or the fail-safe intent can be recorded but never
   dispatched (refusal remains safe — inaction).
4. **Advisory A3:** dispatcher issued_at is caller-attested; mint it
   inside the dispatcher for production wiring.
5. **Adaptive observer unwired:** nothing feeds
   MetaController.note_transition from the pipeline yet (no
   transition hook pinned; none built). The meta-controller, its
   tests, and its bounds are ready for that wiring.
6. **No disk persistence:** all audit records (dispatch_log,
   tuning_log) and state are in-memory; PERSISTENCE_DIR is declared
   as the energy-local boundary only. Nothing untested was built.

## Commit/push note

The workgraph contract asks before committing or pushing. This
handoff artifact was committed and pushed under the owner's standing
ruling of 21 December 2026 ("Landing your own work (commit, merge,
push) is yours; do it and carry on"), which supersedes the
workgraph's ask-first clause for the doer's own work. The chain's
every commit followed the same ruling.

**Handoff verdict: the AEAC chain is complete and verified.** All
implementable tests green, harness green, boundaries pinned by
tests, residual risks and owners named above.

## Post-gate review update — 24 December 2026

The roborev queue (stalled at handoff time) drained the same day and
reviewed the whole chain plus three follow-up fix commits. Findings
and their resolutions, all landed and pushed:

- **14949 (state, two Medium):** the watermark was global and
  uncapped — one future-dated reading inside the skew tolerance
  rejected up to 60s of fresh telemetry, and a lagging feed had
  every reading rejected as out-of-order. Fixed in 54a1a70:
  per-kind watermarks capped at the ingest-time clock, two
  regression tests added.
- **14956 (conditioning tests, Fail):** the pinned dwell
  contradiction was already corrected in-tree at aeac-06 (dated
  comments); the triplicated require_aeac helper lifted into
  energy/src/_aeac_test_support.py in 54a1a70, now probing find_spec
  so real ImportErrors are not masked as tests-first noise.
- **14981 (adaptive, two Low):** tune() counted every kind into one
  shared bounce threshold and never pruned aged transitions. Fixed
  in be5b101: per-kind counting, window pruning, three regression
  tests; the rules test dead diagnostic guard fixed in the same
  commit (14967/14971).
- **15004 (integration seam, Medium):** handle_reading declared
  value Union[float, str], so a gateway-parsed numeric string hit a
  TypeError instead of a sanitized refusal. Fixed in c8cb200: the
  sanitizer refuses non-numeric values as data; the seam pinned to
  float; two regression tests added.
- All other verdicts were clean passes or carried items resolved by
  the commits above; every job was commented and closed.

**Verification re-measured against the updated tree (2026-12-24):**
discovery reports **104 tests, 103 green, 1 pre-existing error**
(the test_soc_event bus-shadowing import, unchanged, core owner's
lane). Per suite: contracts 12, state 28, conditioning 17, rules 12,
adaptive 12, dispatch 12, integration 10. The integration harness
exits 0. The figures recorded above at handoff time (97/96/1)
described the tree at 681c3ab, before the review-driven regression
tests; this section supersedes them for the current tree.

## Second post-gate update — 24 December 2026, later the same day

The first update's figures (104 collected / 103 green / state 28)
described the tree at c8cb200, as the 15143 review correctly caught:
the 15092 bool fix landed after it. Two further items closed since:

- **15092 (sanitizer, Low):** bool is a subclass of int, so a
  JSON-style boolean passed the non-numeric gate and reached the
  range checks as 1 or 0 — an accepted $1 price reading. Fixed in
  4cdec0d: the gate excludes bool explicitly; regression test
  proven red first.
- **15089 (adaptive fix commit, Medium — verify figures):** rebutted
  with measurement, not accepted. The be5b101 commit message's
  102/101/1 matches that exact tree (per-file count: contracts 12,
  state 27, conditioning 17, rules 12, adaptive 12, dispatch 12,
  integration 9 = 101 methods + 1 loader failure). The review's grep
  reconstruction was +1 on state and integration. The same rebuttal
  applies to the 15092 Medium: c8cb200's recorded 104/103/1 matched
  its tree. The conditional skipTest at test_aeac_state.py:377 never (corrected 2026-12-24, roborev 15222: earlier drafts of this record cited line 290)
  fires in this tree (SOC is the only critical kind).

**Verification re-measured against the tree at 4cdec0d (2026-12-24):**
discovery reports **105 collected, 104 green, 1 pre-existing error**
(the test_soc_event bus-shadowing import, unchanged). Per suite:
contracts 12, state 29, conditioning 17, rules 12, adaptive 12,
dispatch 12, integration 10. The integration harness exits 0.
