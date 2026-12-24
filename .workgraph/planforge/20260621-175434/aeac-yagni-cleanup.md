# AEAC YAGNI / scope-cleanup record

**Task:** aeac-15-scope-cleanup (executed 2026-12-24 under mgmt row
wg-experiments-house-aeac-15-scope-cleanup, doer avery)
**Scope reviewed:** energy/src/aeac/ (all chain commits ffde8e8..1db21db),
energy/src/simulator.py, the AEAC test suite.

## Verified clean

- `energy/src/aeint` has never existed (guarded permanently by
  test_aeac_contracts.py: path assertion + import refusal).
- No property/finance imports anywhere in aeac (grep scan; also pinned
  by test_aeac_contracts.py).
- No core imports in aeac at all — the only textual match is a
  docstring in aeac/state explaining why the bus listener is not wired
  (the bus-agnostic ingest seam); pinned by test_aeac_contracts.py's
  core-domain scan.
- No network modules (requests/urllib/socket/http.client/aiohttp)
  anywhere in aeac (pinned by test_aeac_dispatch.py's source scan).
- No external IoT control and no predictive optimizer or ML model
  exists in aeac (structural: no such code was written; capability
  allowlist pinned to gateway-config intents only).
- Dead code removed this pass: one unused `timedelta` import in
  aeac/dispatch (introduced in aeac-12; caught by the AST scan this
  task ran). Nothing else: every other symbol in aeac is either
  pinned by a test or justified by a task acceptance (see below).

## Kept deliberately (not overbuild, with reasons)

- `aeac.contracts.PERSISTENCE_DIR` — declared, never written to.
  Pinned by test_aeac_contracts.py as the energy-local boundary; no
  disk persistence built because nothing pins persistence behavior.
- `aeac.adaptive.MetaController.tuning_log` and
  `aeac.dispatch.Dispatcher.dispatch_log` — in-memory audit records
  beyond direct test demand, required by their tasks' acceptances
  ("tuning... recorded with reason"; "each command records command_id,
  reason, capability source, expiry, and result"). Not persisted to
  disk.
- `aeac.integration.Controller.conditioner` — wired at the ingest seam
  and fed on accepted readings, but its levels are not consumed by the
  V1 rule engine (rules read the raw StateSnapshot, pinned by the
  aeac-08 tests; noted in the integration module docstring). Kept as
  the design's Layer-3 seam for the adaptive observer; see deferred
  issue 3.

## Deferred issues (recorded, not fixed here)

1. **test_soc_event.py fails to import under discovery** —
   `from core.bus.proto_bus import bus` breaks because core/bus.py
   (an older prototype) shadows the core/bus/ package. Pre-existing,
   outside every AEAC touch list. Owner: core's prototype owner. This
   is now the ONLY error in the full discover run (97 tests, 96
   green).
2. **simulator.py retains defects not needed by AEAC** — the shadowed
   core.bus.proto_bus import (module cannot run until issue 1 is
   resolved), real time.sleep calls, and random telemetry values.
   Only the two undefined names were repaired (aeac-14, narrow
   mandate: cloud_bar_cover_multiplier -> _get_cloud_multiplier;
   EnergySolarProductionChanged_ChangedEvent -> the real class).
   Broad rewrite forbidden by the aeac-14 contract.
3. **Adaptive transitions are not fed by the pipeline** — nothing calls
   MetaController.note_transition in the composed Controller; the
   conditioner has no transition-observation hook yet. No test pins
   the wiring, so none was built. Wiring it needs a transition hook on
   SignalConditioner plus Controller->MetaController composition —
   future work when a task pins it.
4. **Agent prototype (energy/src/agent.py) untouched** — pre-AEAC
   listener printing alerts; shares the broken bus import. Unrelated
   to AEAC; left exactly as found.

## Commands run this pass

- `test ! -e energy/src/aeint` — clean.
- Forbidden-import greps (property/finance/core/network) over
  energy/src/aeac/ — clean except the docstring noted above.
- AST unused-import scan over every aeac .py — one hit, removed.
- `python3 -m unittest discover -s energy/src -p '*test*.py'` — 97
  tests, 96 green, 1 pre-existing error (deferred issue 1).
