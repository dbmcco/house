#!/usr/bin/env bash
set -euo pipefail

wg add --id aeac-root 'AEAC final implementation root contract' --description '```wg-contract
schema = 1
mode = "core"
objective = "AEAC final implementation root contract"
touch = [".workgraph/planforge/20260621-175434/plan.final.json"]
acceptance = ["Final plan validates.", "No application code is edited by this planning node."]
verify = ["python3 /Users/braydon/.agents/skills/planforge/scripts/planforge_v2.py validate .workgraph/planforge/20260621-175434/plan.final.json"]
model_role = "plan-anchor"
model_route = "codex:gpt-5.4-mini"
model_tier = "cheap"
model_fit = "risk=low, complexity=docs_only, context=small, verification=strong"
model_escalation_route = "codex:default"
handoff_detail = "high"
small_model_ready = "yes"
```

```specdrift
schema = 1
spec = ["/Users/braydon/projects/experiments/house/docs/superpowers/specs/2026-06-21-implement-the-adaptive-enphase-autonomous-controller-for-the-hou-spec.md"]
check = "does this task remain consistent with the end-state contract?"
```

```speedrift
modules = ["coredrift", "specdrift", "agencydrift"]
pre_task = "./.workgraph/drifts check --task aeac-root --write-log --create-followups"
post_task = "./.workgraph/drifts check --task aeac-root --write-log --create-followups"
```

```agencydrift
profile = "planforge-anchor"
preferred_runtime = "agency"
fallback_runtime = "codexd"
```

Anchor the approved AEAC final plan. This node confirms planning-only status until the user separately authorizes application-code implementation.

Read First:
- AGENTS.md
- energy/AGENTS.md
- docs/superpowers/specs/2026-06-21-aeac-design.md
- .workgraph/planforge/20260621-175434/critic.json

Implementation Steps:
- Confirm this node is a planning anchor.
- Do not scaffold or edit app code.
- Use the final plan as the execution graph only after explicit user authorization.

Edge Cases:
- The repo contains user-created untracked files; do not revert them.
- Nested module .git directories exist and should not be touched by this plan.

Rollback:
If planning direction changes, replace only PlanForge artifacts under this session.

Roborev: not required

Small Model Ready: yes

Escalation Conditions:
- Final plan validation fails.
- User asks to execute implementation in this planning-only turn.

Acceptance:
- Final plan validates.
- No application code is edited by this planning node.
' --model codex:gpt-5.4-mini
wg add --id aeac-00-registry-preflight 'Validate model routes and Workgraph readiness' --description '```wg-contract
schema = 1
mode = "core"
objective = "Validate model routes and Workgraph readiness"
touch = [".workgraph/planforge/20260621-175434/route-preflight.md"]
acceptance = ["codex:gpt-5.4-mini, codex:default, and codex:gpt-5.5 are confirmed or mapped to approved registry route names.", "No silent provider/model substitution is allowed.", "Workgraph readiness and service status are recorded."]
verify = ["test -s .workgraph/planforge/20260621-175434/route-preflight.md"]
model_role = "execution-preflight"
model_route = "codex:gpt-5.4-mini"
model_tier = "cheap"
model_fit = "risk=low, complexity=docs_only, context=medium, verification=strong"
model_escalation_route = "codex:default"
handoff_detail = "high"
small_model_ready = "yes"
```

```specdrift
schema = 1
spec = ["/Users/braydon/projects/experiments/house/docs/superpowers/specs/2026-06-21-implement-the-adaptive-enphase-autonomous-controller-for-the-hou-spec.md"]
check = "does this task remain consistent with the end-state contract?"
```

```speedrift
modules = ["coredrift", "agencydrift", "fixdrift"]
pre_task = "./.workgraph/drifts check --task aeac-00-registry-preflight --write-log --create-followups"
post_task = "./.workgraph/drifts check --task aeac-00-registry-preflight --write-log --create-followups"
```

```agencydrift
profile = "preflight"
preferred_runtime = "agency"
fallback_runtime = "codexd"
```

Validate central registry route names, Workgraph status, and execution constraints before any application-code task runs.

Read First:
- /Users/braydon/projects/experiments/paia-agent-runtime/config/cognition-presets.toml
- .workgraph/planforge/20260621-175434/evidence.json
- .workgraph/planforge/20260621-175434/planner.request.json

Implementation Steps:
- Inspect the central registry for execution route names and Codex/Codexd surfaces.
- Write route-preflight.md with confirmed route names or human escalation.
- Record Workgraph service status and whether wg init/service startup is required before execution.

Edge Cases:
- Registry has Codex CLI surface but no Codexd route entries.
- Workgraph status and wg ready disagree.
- Another house agent is active in tmux.

Rollback:
If route validation fails, do not run implementation nodes; keep the preflight artifact as evidence.

Roborev: not required

Small Model Ready: yes

Escalation Conditions:
- Any selected route is unavailable.
- Only a non-approved provider route is available.
- Workgraph cannot be initialized without destructive action.

Acceptance:
- codex:gpt-5.4-mini, codex:default, and codex:gpt-5.5 are confirmed or mapped to approved registry route names.
- No silent provider/model substitution is allowed.
- Workgraph readiness and service status are recorded.
' --model codex:gpt-5.4-mini --after aeac-root
wg add --id aeac-01-enphase-upstream-audit 'Inspect Enphase API docs, auth, endpoints, and control semantics' --description '```wg-contract
schema = 1
mode = "core"
objective = "Inspect Enphase API docs, auth, endpoints, and control semantics"
touch = [".workgraph/planforge/20260621-175434/enphase-capability-audit.md"]
acceptance = ["Audit names exact official-doc sources and dates reviewed.", "Audit separates telemetry, configuration intents, and unsupported raw switching.", "Audit records auth/account/gateway requirements, rate limits, reversibility, idempotency options, and failure modes.", "Dispatcher implementation is blocked unless the audit defines safe supported intents or simulator-only fallbacks."]
verify = ["test -s .workgraph/planforge/20260621-175434/enphase-capability-audit.md"]
model_role = "upstream-capability-reviewer"
model_route = "codex:gpt-5.5"
model_tier = "premium"
model_fit = "risk=high, complexity=cross_system, context=large, verification=weak"
model_escalation_route = "manual"
handoff_detail = "high"
small_model_ready = "yes"
```

```specdrift
schema = 1
spec = ["/Users/braydon/projects/experiments/house/docs/superpowers/specs/2026-06-21-implement-the-adaptive-enphase-autonomous-controller-for-the-hou-spec.md"]
check = "does this task remain consistent with the end-state contract?"
```

```speedrift
modules = ["coredrift", "specdrift", "depsdrift", "datadrift", "reviewdrift"]
pre_task = "./.workgraph/drifts check --task aeac-01-enphase-upstream-audit --write-log --create-followups"
post_task = "./.workgraph/drifts check --task aeac-01-enphase-upstream-audit --write-log --create-followups"
```

```agencydrift
profile = "upstream-research"
preferred_runtime = "agency"
fallback_runtime = "codexd"
```

Before command implementation, inspect official Enphase API documentation and local authorization constraints to determine whether V1 can write battery, solar, or EVSE configuration intents and under what limits.

Read First:
- docs/superpowers/specs/2026-06-21-aeac-design.md
- energy/README.md
- energy/src/events.py
- .workgraph/planforge/20260621-175434/evidence.json

Implementation Steps:
- Find and read official Enphase developer/API docs relevant to IQ Gateway, battery, solar, EVSE, auth, and configuration writes.
- Record which controls are available through documented endpoints and which require app, installer, gateway-local, or cloud account scope.
- Translate supported write capabilities into high-level configuration intent names with required preconditions.
- Mark unsupported claims as no-op or simulator-only.
- Escalate before any live write or credential use.

Edge Cases:
- Docs expose telemetry but not writes.
- Writes require installer privileges.
- Endpoint exists but is not reversible or not idempotent.
- EVSE control semantics differ from battery mode semantics.
- Rate limits make fast adaptive loops unsafe.

Rollback:
If controls are unsupported, keep AEAC dispatch limited to audited no-op/simulator intents and do not add network write code.

Roborev: required

Small Model Ready: yes

Escalation Conditions:
- Official docs cannot be accessed.
- Capabilities conflict with design assumptions.
- Validation would require live hardware writes.
- Auth scope is unclear or production-like.

Acceptance:
- Audit names exact official-doc sources and dates reviewed.
- Audit separates telemetry, configuration intents, and unsupported raw switching.
- Audit records auth/account/gateway requirements, rate limits, reversibility, idempotency options, and failure modes.
- Dispatcher implementation is blocked unless the audit defines safe supported intents or simulator-only fallbacks.
' --model codex:gpt-5.5 --after aeac-00-registry-preflight
wg add --id aeac-02-contract-tests 'Write AEAC contract and module-boundary tests first' --description '```wg-contract
schema = 1
mode = "core"
objective = "Write AEAC contract and module-boundary tests first"
touch = ["energy/src/test_aeac_contracts.py"]
acceptance = ["Tests fail before implementation for missing AEAC contracts.", "Tests assert energy/src/aeac path and reject energy/src/aeint typo.", "Tests assert no property/finance imports and no core domain logic."]
verify = ["python3 -m unittest discover -s energy/src -p '"'"'*test*.py'"'"'"]
model_role = "contract-test-author"
model_route = "codex:default"
model_tier = "standard"
model_fit = "risk=medium, complexity=shared_module, context=medium, verification=moderate"
model_escalation_route = "codex:gpt-5.5"
handoff_detail = "high"
small_model_ready = "yes"
```

```specdrift
schema = 1
spec = ["/Users/braydon/projects/experiments/house/docs/superpowers/specs/2026-06-21-implement-the-adaptive-enphase-autonomous-controller-for-the-hou-spec.md"]
check = "does this task remain consistent with the end-state contract?"
```

```speedrift
modules = ["coredrift", "specdrift", "archdrift", "datadrift", "yagnidrift"]
pre_task = "./.workgraph/drifts check --task aeac-02-contract-tests --write-log --create-followups"
post_task = "./.workgraph/drifts check --task aeac-02-contract-tests --write-log --create-followups"
```

```agencydrift
profile = "tests"
preferred_runtime = "agency"
fallback_runtime = "codexd"
```

Create tests that pin explicit AEAC event/intent contracts, module-local persistence boundaries, and path naming before layer implementation begins.

Read First:
- AGENTS.md
- energy/AGENTS.md
- core/AGENTS.md
- energy/src/events.py
- core/bus/proto_bus.py

Implementation Steps:
- Write tests for AEAC command intent shape, telemetry input shape, and audit provenance fields.
- Assert event bus remains transient and state persistence is energy-local.
- Assert external IoT systems are not controlled in V1.

Edge Cases:
- Existing core/bus.py and core/bus/proto_bus.py represent different bus prototypes.
- Nested module repos may confuse path discovery.
- Existing event classes may need extension but not hidden coupling.

Rollback:
Remove only AEAC contract tests if cancelled; do not alter existing user prototype files.

Roborev: not required

Small Model Ready: yes

Escalation Conditions:
- Tests require modifying core contracts.
- Boundary test reveals existing cross-module import cycle.

Acceptance:
- Tests fail before implementation for missing AEAC contracts.
- Tests assert energy/src/aeac path and reject energy/src/aeint typo.
- Tests assert no property/finance imports and no core domain logic.
' --model codex:default --after aeac-01-enphase-upstream-audit
wg add --id aeac-03-state-tests 'Write state freshness and monotonicity tests first' --description '```wg-contract
schema = 1
mode = "core"
objective = "Write state freshness and monotonicity tests first"
touch = ["energy/src/test_aeac_state.py"]
acceptance = ["Tests cover stale event rejection, out-of-order rejection, missing source handling, timestamp watermarks, and fail-safe snapshot flags."]
verify = ["python3 -m unittest discover -s energy/src -p '"'"'*test*.py'"'"'"]
model_role = "state-test-author"
model_route = "codex:default"
model_tier = "standard"
model_fit = "risk=medium, complexity=small_component, context=medium, verification=strong"
model_escalation_route = "codex:gpt-5.5"
handoff_detail = "high"
small_model_ready = "yes"
```

```specdrift
schema = 1
spec = ["/Users/braydon/projects/experiments/house/docs/superpowers/specs/2026-06-21-implement-the-adaptive-enphase-autonomous-controller-for-the-hou-spec.md"]
check = "does this task remain consistent with the end-state contract?"
```

```speedrift
modules = ["coredrift", "specdrift", "datadrift"]
pre_task = "./.workgraph/drifts check --task aeac-03-state-tests --write-log --create-followups"
post_task = "./.workgraph/drifts check --task aeac-03-state-tests --write-log --create-followups"
```

```agencydrift
profile = "tests"
preferred_runtime = "agency"
fallback_runtime = "codexd"
```

Create deterministic tests for telemetry sanitization, freshness TTL, timestamp monotonicity, and coherent local snapshot behavior.

Read First:
- docs/superpowers/specs/2026-06-21-aeac-design.md
- energy/src/events.py
- energy/src/test_soc_event.py

Implementation Steps:
- Use fake clocks and explicit timestamps.
- Write tests before any state implementation.
- Pin expected fail-safe state when critical telemetry is stale or malformed.

Edge Cases:
- Clock skew.
- Duplicate timestamps.
- Negative price or SoC over 100.
- Partial telemetry snapshot.

Rollback:
Remove only AEAC state tests if cancelled.

Roborev: not required

Small Model Ready: yes

Escalation Conditions:
- State requires long-term history outside module-local persistence.
- Existing event data lacks required provenance fields.

Acceptance:
- Tests cover stale event rejection, out-of-order rejection, missing source handling, timestamp watermarks, and fail-safe snapshot flags.
' --model codex:default --after aeac-02-contract-tests
wg add --id aeac-04-state-implementation 'Implement state store, listener, and sanitizer' --description '```wg-contract
schema = 1
mode = "core"
objective = "Implement state store, listener, and sanitizer"
touch = ["energy/src/aeac/state/"]
acceptance = ["State tests pass.", "State persistence is local to energy/src/aeac.", "No core/property/finance domain imports are introduced."]
verify = ["python3 -m unittest discover -s energy/src -p '"'"'*test*.py'"'"'", "python3 -m py_compile energy/src/aeac/state/*.py"]
model_role = "state-implementation-agent"
model_route = "codex:default"
model_tier = "standard"
model_fit = "risk=medium, complexity=small_component, context=medium, verification=strong"
model_escalation_route = "codex:gpt-5.5"
handoff_detail = "high"
small_model_ready = "yes"
```

```specdrift
schema = 1
spec = ["/Users/braydon/projects/experiments/house/docs/superpowers/specs/2026-06-21-implement-the-adaptive-enphase-autonomous-controller-for-the-hou-spec.md"]
check = "does this task remain consistent with the end-state contract?"
```

```speedrift
modules = ["coredrift", "specdrift", "datadrift", "archdrift", "fixdrift"]
pre_task = "./.workgraph/drifts check --task aeac-04-state-implementation --write-log --create-followups"
post_task = "./.workgraph/drifts check --task aeac-04-state-implementation --write-log --create-followups"
```

```agencydrift
profile = "implementation"
preferred_runtime = "agency"
fallback_runtime = "codexd"
```

Implement AEAC state ingestion under energy/src/aeac with module-local snapshot state, watermarks, TTL validation, and explicit fail-safe flags.

Read First:
- energy/src/events.py
- core/bus/proto_bus.py
- energy/src/agent.py
- energy/src/test_aeac_state.py

Implementation Steps:
- Create energy/src/aeac/state only after tests exist.
- Implement sanitizer and snapshot objects with explicit provenance.
- Reject stale or regressive events.
- Expose fail-safe status for rule arbitration.

Edge Cases:
- Unknown battery ID.
- Mixed timezone awareness.
- Missing price telemetry.
- Backfilled simulator events.

Rollback:
Remove only files created under energy/src/aeac/state if this node is reverted.

Roborev: not required

Small Model Ready: yes

Escalation Conditions:
- Implementation requires core bus redesign.
- Tests reveal event schema must change globally.

Acceptance:
- State tests pass.
- State persistence is local to energy/src/aeac.
- No core/property/finance domain imports are introduced.
' --model codex:default --after aeac-03-state-tests
wg add --id aeac-05-conditioning-tests 'Write hysteresis and dwell-time tests first' --description '```wg-contract
schema = 1
mode = "core"
objective = "Write hysteresis and dwell-time tests first"
touch = ["energy/src/test_aeac_conditioning.py"]
acceptance = ["Tests prove no rapid toggling across price, SoC, or solar thresholds.", "Dwell and hysteresis can be tuned by adaptive layer later."]
verify = ["python3 -m unittest discover -s energy/src -p '"'"'*test*.py'"'"'"]
model_role = "conditioning-test-author"
model_route = "codex:default"
model_tier = "standard"
model_fit = "risk=medium, complexity=small_component, context=medium, verification=strong"
model_escalation_route = "codex:gpt-5.5"
handoff_detail = "high"
small_model_ready = "yes"
```

```specdrift
schema = 1
spec = ["/Users/braydon/projects/experiments/house/docs/superpowers/specs/2026-06-21-implement-the-adaptive-enphase-autonomous-controller-for-the-hou-spec.md"]
check = "does this task remain consistent with the end-state contract?"
```

```speedrift
modules = ["coredrift", "specdrift", "datadrift", "yagnidrift"]
pre_task = "./.workgraph/drifts check --task aeac-05-conditioning-tests --write-log --create-followups"
post_task = "./.workgraph/drifts check --task aeac-05-conditioning-tests --write-log --create-followups"
```

```agencydrift
profile = "tests"
preferred_runtime = "agency"
fallback_runtime = "codexd"
```

Create tests for signal conditioning, including entry and exit thresholds, minimum dwell time, deterministic clocks, and noise resistance.

Read First:
- energy/src/test_aeac_state.py
- docs/superpowers/specs/2026-06-21-aeac-design.md

Implementation Steps:
- Write failing tests for threshold entry and exit bands.
- Use fake time to test dwell windows.
- Include bounce scenarios near threshold values.

Edge Cases:
- Price oscillates at threshold.
- SoC moves around reserve boundary.
- Dwell timer resets incorrectly.
- Adapted hysteresis remains within configured limits.

Rollback:
Remove only conditioning tests if cancelled.

Roborev: not required

Small Model Ready: yes

Escalation Conditions:
- Test requires real-time sleeps.
- Threshold semantics conflict with adaptive tuning.

Acceptance:
- Tests prove no rapid toggling across price, SoC, or solar thresholds.
- Dwell and hysteresis can be tuned by adaptive layer later.
' --model codex:default --after aeac-04-state-implementation
wg add --id aeac-06-conditioning-implementation 'Implement signal conditioning guards' --description '```wg-contract
schema = 1
mode = "core"
objective = "Implement signal conditioning guards"
touch = ["energy/src/aeac/conditioning/"]
acceptance = ["Conditioning tests pass.", "No wall-clock sleeps are used in unit logic.", "Adaptive layer can adjust allowed hysteresis and dwell parameters later."]
verify = ["python3 -m unittest discover -s energy/src -p '"'"'*test*.py'"'"'", "python3 -m py_compile energy/src/aeac/conditioning/*.py"]
model_role = "conditioning-implementation-agent"
model_route = "codex:default"
model_tier = "standard"
model_fit = "risk=medium, complexity=small_component, context=medium, verification=strong"
model_escalation_route = "codex:gpt-5.5"
handoff_detail = "high"
small_model_ready = "yes"
```

```specdrift
schema = 1
spec = ["/Users/braydon/projects/experiments/house/docs/superpowers/specs/2026-06-21-implement-the-adaptive-enphase-autonomous-controller-for-the-hou-spec.md"]
check = "does this task remain consistent with the end-state contract?"
```

```speedrift
modules = ["coredrift", "specdrift", "datadrift", "fixdrift"]
pre_task = "./.workgraph/drifts check --task aeac-06-conditioning-implementation --write-log --create-followups"
post_task = "./.workgraph/drifts check --task aeac-06-conditioning-implementation --write-log --create-followups"
```

```agencydrift
profile = "implementation"
preferred_runtime = "agency"
fallback_runtime = "codexd"
```

Implement hysteresis bands and dwell-time conditioning as pure, deterministic energy-module components.

Read First:
- energy/src/test_aeac_conditioning.py
- energy/src/aeac/state/

Implementation Steps:
- Implement pure functions/classes with injected clock or timestamps.
- Represent entry and exit thresholds explicitly.
- Represent dwell state without using the event bus as storage.

Edge Cases:
- First observation has no previous state.
- Dwell expires exactly at boundary.
- Invalid parameter values.
- Adapted values hit configured maximum.

Rollback:
Remove only files created under energy/src/aeac/conditioning if reverted.

Roborev: not required

Small Model Ready: yes

Escalation Conditions:
- Implementation needs background scheduler.
- Dwell requires cross-module persistence.

Acceptance:
- Conditioning tests pass.
- No wall-clock sleeps are used in unit logic.
- Adaptive layer can adjust allowed hysteresis and dwell parameters later.
' --model codex:default --after aeac-05-conditioning-tests
wg add --id aeac-07-rule-tests 'Write rule arbitration tests first' --description '```wg-contract
schema = 1
mode = "core"
objective = "Write rule arbitration tests first"
touch = ["energy/src/test_aeac_rules.py"]
acceptance = ["Tests prove hardware safety beats reserve, reserve beats override when unsafe, override beats economic optimization when safe, and fail-safe wins on stale critical inputs."]
verify = ["python3 -m unittest discover -s energy/src -p '"'"'*test*.py'"'"'"]
model_role = "rule-test-author"
model_route = "codex:default"
model_tier = "standard"
model_fit = "risk=high, complexity=small_component, context=medium, verification=strong"
model_escalation_route = "codex:gpt-5.5"
handoff_detail = "high"
small_model_ready = "yes"
```

```specdrift
schema = 1
spec = ["/Users/braydon/projects/experiments/house/docs/superpowers/specs/2026-06-21-implement-the-adaptive-enphase-autonomous-controller-for-the-hou-spec.md"]
check = "does this task remain consistent with the end-state contract?"
```

```speedrift
modules = ["coredrift", "specdrift", "datadrift", "yagnidrift"]
pre_task = "./.workgraph/drifts check --task aeac-07-rule-tests --write-log --create-followups"
post_task = "./.workgraph/drifts check --task aeac-07-rule-tests --write-log --create-followups"
```

```agencydrift
profile = "tests"
preferred_runtime = "agency"
fallback_runtime = "codexd"
```

Create tests for rule priority and arbitration before the rule engine implementation.

Read First:
- docs/superpowers/specs/2026-06-21-aeac-design.md
- energy/src/test_aeac_state.py
- energy/src/test_aeac_conditioning.py

Implementation Steps:
- Write prioritized arbitration cases.
- Use command intent outputs rather than hardware writes.
- Include no-action cases when data is insufficient.

Edge Cases:
- Conflicting rules produce deterministic winner.
- Equal priority tie is explicit.
- User override cannot violate safety reserve.
- Economic optimization is skipped on stale price.

Rollback:
Remove only rule tests if cancelled.

Roborev: not required

Small Model Ready: yes

Escalation Conditions:
- Rule hierarchy conflicts with user-approved spec.
- Fail-safe behavior is unclear.

Acceptance:
- Tests prove hardware safety beats reserve, reserve beats override when unsafe, override beats economic optimization when safe, and fail-safe wins on stale critical inputs.
' --model codex:default --after aeac-06-conditioning-implementation
wg add --id aeac-08-rule-implementation 'Implement prioritized rule engine' --description '```wg-contract
schema = 1
mode = "core"
objective = "Implement prioritized rule engine"
touch = ["energy/src/aeac/rules/"]
acceptance = ["Rule tests pass.", "Rule outputs are intents with reasons and no direct hardware calls.", "Safety and reserve logic cannot be bypassed by economic optimization."]
verify = ["python3 -m unittest discover -s energy/src -p '"'"'*test*.py'"'"'", "python3 -m py_compile energy/src/aeac/rules/*.py"]
model_role = "rule-implementation-agent"
model_route = "codex:default"
model_tier = "standard"
model_fit = "risk=high, complexity=small_component, context=medium, verification=strong"
model_escalation_route = "codex:gpt-5.5"
handoff_detail = "high"
small_model_ready = "yes"
```

```specdrift
schema = 1
spec = ["/Users/braydon/projects/experiments/house/docs/superpowers/specs/2026-06-21-implement-the-adaptive-enphase-autonomous-controller-for-the-hou-spec.md"]
check = "does this task remain consistent with the end-state contract?"
```

```speedrift
modules = ["coredrift", "specdrift", "datadrift", "fixdrift", "yagnidrift"]
pre_task = "./.workgraph/drifts check --task aeac-08-rule-implementation --write-log --create-followups"
post_task = "./.workgraph/drifts check --task aeac-08-rule-implementation --write-log --create-followups"
```

```agencydrift
profile = "implementation"
preferred_runtime = "agency"
fallback_runtime = "codexd"
```

Implement AEAC rule evaluation and arbitration using explicit priorities and guarded command intents.

Read First:
- energy/src/test_aeac_rules.py
- energy/src/aeac/state/
- energy/src/aeac/conditioning/

Implementation Steps:
- Implement explicit priority constants or enum-like values.
- Return structured candidate intents and arbitration result.
- Keep economic thresholds configurable and simple.
- Do not implement predictive optimization.

Edge Cases:
- No rules fire.
- Multiple rules fire.
- Critical sensor stale.
- Manual override present but unsafe.

Rollback:
Remove only files created under energy/src/aeac/rules if reverted.

Roborev: not required

Small Model Ready: yes

Escalation Conditions:
- Need for predictive optimizer emerges.
- Rule output requires unsupported Enphase endpoint.

Acceptance:
- Rule tests pass.
- Rule outputs are intents with reasons and no direct hardware calls.
- Safety and reserve logic cannot be bypassed by economic optimization.
' --model codex:default --after aeac-07-rule-tests
wg add --id aeac-09-adaptive-tests 'Write adaptive stability tests first' --description '```wg-contract
schema = 1
mode = "core"
objective = "Write adaptive stability tests first"
touch = ["energy/src/test_aeac_adaptive.py"]
acceptance = ["Tests detect transition frequency above threshold.", "Tests prove hysteresis widening or dwell increases are bounded and monotonic within limits.", "Tests prove adaptation never lowers safety reserve."]
verify = ["python3 -m unittest discover -s energy/src -p '"'"'*test*.py'"'"'"]
model_role = "adaptive-test-author"
model_route = "codex:default"
model_tier = "standard"
model_fit = "risk=high, complexity=small_component, context=medium, verification=strong"
model_escalation_route = "codex:gpt-5.5"
handoff_detail = "high"
small_model_ready = "yes"
```

```specdrift
schema = 1
spec = ["/Users/braydon/projects/experiments/house/docs/superpowers/specs/2026-06-21-implement-the-adaptive-enphase-autonomous-controller-for-the-hou-spec.md"]
check = "does this task remain consistent with the end-state contract?"
```

```speedrift
modules = ["coredrift", "specdrift", "datadrift", "yagnidrift"]
pre_task = "./.workgraph/drifts check --task aeac-09-adaptive-tests --write-log --create-followups"
post_task = "./.workgraph/drifts check --task aeac-09-adaptive-tests --write-log --create-followups"
```

```agencydrift
profile = "tests"
preferred_runtime = "agency"
fallback_runtime = "codexd"
```

Create tests for the stability monitor and adaptive auto-tuning of hysteresis and dwell time.

Read First:
- docs/superpowers/specs/2026-06-21-aeac-design.md
- energy/src/test_aeac_conditioning.py
- energy/src/test_aeac_rules.py

Implementation Steps:
- Define transition history fixture with deterministic timestamps.
- Test stable cases do not tune.
- Test bounce cases tune conservatively.
- Test caps prevent runaway tuning.

Edge Cases:
- Transition bursts then quiet period.
- Maximum hysteresis reached.
- Dwell cap reached.
- Insufficient history.

Rollback:
Remove only adaptive tests if cancelled.

Roborev: not required

Small Model Ready: yes

Escalation Conditions:
- Adaptive behavior becomes predictive optimization.
- Tuning policy conflicts with reserve safety.

Acceptance:
- Tests detect transition frequency above threshold.
- Tests prove hysteresis widening or dwell increases are bounded and monotonic within limits.
- Tests prove adaptation never lowers safety reserve.
' --model codex:default --after aeac-08-rule-implementation
wg add --id aeac-10-adaptive-implementation 'Implement adaptive stability monitor' --description '```wg-contract
schema = 1
mode = "core"
objective = "Implement adaptive stability monitor"
touch = ["energy/src/aeac/meta/"]
acceptance = ["Adaptive tests pass.", "Tuning is bounded, explainable, and recorded with reason.", "No predictive optimizer or ML model is introduced."]
verify = ["python3 -m unittest discover -s energy/src -p '"'"'*test*.py'"'"'", "python3 -m py_compile energy/src/aeac/meta/*.py"]
model_role = "adaptive-implementation-agent"
model_route = "codex:default"
model_tier = "standard"
model_fit = "risk=high, complexity=small_component, context=medium, verification=strong"
model_escalation_route = "codex:gpt-5.5"
handoff_detail = "high"
small_model_ready = "yes"
```

```specdrift
schema = 1
spec = ["/Users/braydon/projects/experiments/house/docs/superpowers/specs/2026-06-21-implement-the-adaptive-enphase-autonomous-controller-for-the-hou-spec.md"]
check = "does this task remain consistent with the end-state contract?"
```

```speedrift
modules = ["coredrift", "specdrift", "datadrift", "fixdrift", "yagnidrift"]
pre_task = "./.workgraph/drifts check --task aeac-10-adaptive-implementation --write-log --create-followups"
post_task = "./.workgraph/drifts check --task aeac-10-adaptive-implementation --write-log --create-followups"
```

```agencydrift
profile = "implementation"
preferred_runtime = "agency"
fallback_runtime = "codexd"
```

Implement the meta-controller that monitors state transition frequency and adjusts hysteresis or dwell parameters to prevent bouncing.

Read First:
- energy/src/test_aeac_adaptive.py
- energy/src/aeac/conditioning/
- energy/src/aeac/rules/

Implementation Steps:
- Implement transition frequency tracking using module-local state.
- Adjust only configured hysteresis or dwell parameters.
- Record tuning reason and before/after values.
- Do not use event bus as historical storage.

Edge Cases:
- No prior transition.
- Repeated fail-safe transitions.
- Parameter cap reached.
- Quiet period after tuning.

Rollback:
Remove only files created under energy/src/aeac/meta if reverted.

Roborev: not required

Small Model Ready: yes

Escalation Conditions:
- Tuning requires long-term analytics.
- Adaptive state leaks outside energy module.

Acceptance:
- Adaptive tests pass.
- Tuning is bounded, explainable, and recorded with reason.
- No predictive optimizer or ML model is introduced.
' --model codex:default --after aeac-09-adaptive-tests
wg add --id aeac-11-dispatch-tests 'Write command idempotency, expiry, and capability tests first' --description '```wg-contract
schema = 1
mode = "core"
objective = "Write command idempotency, expiry, and capability tests first"
touch = ["energy/src/test_aeac_dispatch.py"]
acceptance = ["Tests cover command_id dedupe, command expiry, audit reason, unsupported-capability fallback, fail-safe intent, and no live endpoint calls."]
verify = ["python3 -m unittest discover -s energy/src -p '"'"'*test*.py'"'"'"]
model_role = "dispatch-test-author"
model_route = "codex:default"
model_tier = "standard"
model_fit = "risk=high, complexity=small_component, context=medium, verification=strong"
model_escalation_route = "codex:gpt-5.5"
handoff_detail = "high"
small_model_ready = "yes"
```

```specdrift
schema = 1
spec = ["/Users/braydon/projects/experiments/house/docs/superpowers/specs/2026-06-21-implement-the-adaptive-enphase-autonomous-controller-for-the-hou-spec.md"]
check = "does this task remain consistent with the end-state contract?"
```

```speedrift
modules = ["coredrift", "specdrift", "datadrift", "depsdrift", "yagnidrift"]
pre_task = "./.workgraph/drifts check --task aeac-11-dispatch-tests --write-log --create-followups"
post_task = "./.workgraph/drifts check --task aeac-11-dispatch-tests --write-log --create-followups"
```

```agencydrift
profile = "tests"
preferred_runtime = "agency"
fallback_runtime = "codexd"
```

Create tests for command dispatcher behavior using the upstream audit artifact as the capability source.

Read First:
- .workgraph/planforge/20260621-175434/enphase-capability-audit.md
- energy/src/test_aeac_rules.py
- docs/superpowers/specs/2026-06-21-aeac-design.md

Implementation Steps:
- Use fake capability maps derived from the audit.
- Write tests for supported configuration intents only.
- Write tests that unsupported raw switching cannot be dispatched.
- Write tests for expiry and duplicate command IDs.

Edge Cases:
- Audit says no writes supported.
- Command is expired before dispatch.
- Duplicate command has conflicting payload.
- Network client is absent.

Rollback:
Remove only dispatch tests if cancelled.

Roborev: not required

Small Model Ready: yes

Escalation Conditions:
- Audit artifact is missing or incomplete.
- Tests require real credentials.

Acceptance:
- Tests cover command_id dedupe, command expiry, audit reason, unsupported-capability fallback, fail-safe intent, and no live endpoint calls.
' --model codex:default --after aeac-10-adaptive-implementation
wg add --id aeac-12-dispatch-implementation 'Implement audited command dispatcher' --description '```wg-contract
schema = 1
mode = "core"
objective = "Implement audited command dispatcher"
touch = ["energy/src/aeac/dispatch/"]
acceptance = ["Dispatch tests pass.", "Dispatcher performs no live network writes unless explicitly gated by audited capability and separate human approval.", "Each command records command_id, reason, capability source, expiry, and result."]
verify = ["python3 -m unittest discover -s energy/src -p '"'"'*test*.py'"'"'", "python3 -m py_compile energy/src/aeac/dispatch/*.py"]
model_role = "dispatch-implementation-agent"
model_route = "codex:default"
model_tier = "standard"
model_fit = "risk=high, complexity=shared_module, context=large, verification=moderate"
model_escalation_route = "codex:gpt-5.5"
handoff_detail = "high"
small_model_ready = "yes"
```

```specdrift
schema = 1
spec = ["/Users/braydon/projects/experiments/house/docs/superpowers/specs/2026-06-21-implement-the-adaptive-enphase-autonomous-controller-for-the-hou-spec.md"]
check = "does this task remain consistent with the end-state contract?"
```

```speedrift
modules = ["coredrift", "specdrift", "datadrift", "depsdrift", "fixdrift", "yagnidrift"]
pre_task = "./.workgraph/drifts check --task aeac-12-dispatch-implementation --write-log --create-followups"
post_task = "./.workgraph/drifts check --task aeac-12-dispatch-implementation --write-log --create-followups"
```

```agencydrift
profile = "implementation"
preferred_runtime = "agency"
fallback_runtime = "codexd"
```

Implement dispatcher behavior that translates high-level AEAC intents into audited Enphase configuration intents or explicit simulator/no-op fallbacks.

Read First:
- .workgraph/planforge/20260621-175434/enphase-capability-audit.md
- energy/src/test_aeac_dispatch.py
- energy/src/aeac/rules/

Implementation Steps:
- Implement a capability registry from audited intent names.
- Implement idempotency cache and expiry checks in energy-local state.
- Implement no-op/simulator fallback for unsupported intents.
- Do not hardcode undocumented endpoint URLs or credential variable names.

Edge Cases:
- No write capabilities verified.
- Command retry after timeout.
- Conflicting duplicate command.
- Fail-safe command generated during API outage.

Rollback:
Remove only files created under energy/src/aeac/dispatch if reverted; keep audit artifact.

Roborev: required

Small Model Ready: yes

Escalation Conditions:
- Implementation needs live Enphase write credentials.
- Unsupported endpoint is tempting to infer.
- Command side effects are not reversible.

Acceptance:
- Dispatch tests pass.
- Dispatcher performs no live network writes unless explicitly gated by audited capability and separate human approval.
- Each command records command_id, reason, capability source, expiry, and result.
' --model codex:default --after aeac-11-dispatch-tests
wg add --id aeac-13-integration-tests 'Write simulator integration tests first' --description '```wg-contract
schema = 1
mode = "core"
objective = "Write simulator integration tests first"
touch = ["energy/src/integration_test.py", "energy/src/test_aeac_integration.py"]
acceptance = ["Integration tests fail before simulator updates.", "Tests cover normal economic intent, stale telemetry fail-safe, bouncing prevention, and unsupported-capability fallback."]
verify = ["python3 energy/src/integration_test.py", "python3 -m unittest discover -s energy/src -p '"'"'*test*.py'"'"'"]
model_role = "integration-test-author"
model_route = "codex:default"
model_tier = "standard"
model_fit = "risk=medium, complexity=shared_module, context=medium, verification=moderate"
model_escalation_route = "codex:gpt-5.5"
handoff_detail = "high"
small_model_ready = "yes"
```

```specdrift
schema = 1
spec = ["/Users/braydon/projects/experiments/house/docs/superpowers/specs/2026-06-21-implement-the-adaptive-enphase-autonomous-controller-for-the-hou-spec.md"]
check = "does this task remain consistent with the end-state contract?"
```

```speedrift
modules = ["coredrift", "specdrift", "datadrift", "fixdrift", "yagnidrift"]
pre_task = "./.workgraph/drifts check --task aeac-13-integration-tests --write-log --create-followups"
post_task = "./.workgraph/drifts check --task aeac-13-integration-tests --write-log --create-followups"
```

```agencydrift
profile = "tests"
preferred_runtime = "agency"
fallback_runtime = "codexd"
```

Create simulator integration tests for telemetry ingestion, guarded decision cycle, command consumption, fail-safe reserve, and no-real-hardware behavior.

Read First:
- energy/src/simulator.py
- energy/src/integration_test.py
- core/bus/proto_bus.py
- energy/src/test_aeac_dispatch.py

Implementation Steps:
- Write deterministic simulator integration fixtures.
- Avoid real sleeps where possible.
- Use fake command sink.
- Keep weather/Nest/external IoT out of control scope.

Edge Cases:
- Existing simulator has undefined names.
- Existing integration script calls simulator.run rather than run_fixed.
- Weather events are monitoring-only.
- Bus subscribers persist between tests.

Rollback:
Revert only integration test edits if cancelled.

Roborev: not required

Small Model Ready: yes

Escalation Conditions:
- Simulator requires broad rewrite.
- Integration tests require real clock sleeps or real credentials.

Acceptance:
- Integration tests fail before simulator updates.
- Tests cover normal economic intent, stale telemetry fail-safe, bouncing prevention, and unsupported-capability fallback.
' --model codex:default --after aeac-12-dispatch-implementation
wg add --id aeac-14-integration-implementation 'Integrate AEAC with simulator command loop' --description '```wg-contract
schema = 1
mode = "core"
objective = "Integrate AEAC with simulator command loop"
touch = ["energy/src/simulator.py", "energy/src/integration_test.py", "energy/src/aeac/"]
acceptance = ["Integration tests pass.", "Simulator defects required by AEAC are fixed narrowly.", "Command consumption remains simulator-only and no external IoT control is added."]
verify = ["python3 energy/src/integration_test.py", "python3 -m unittest discover -s energy/src -p '"'"'*test*.py'"'"'", "python3 -m py_compile core/bus/proto_bus.py energy/src/*.py"]
model_role = "integration-implementation-agent"
model_route = "codex:default"
model_tier = "standard"
model_fit = "risk=medium, complexity=shared_module, context=large, verification=moderate"
model_escalation_route = "codex:gpt-5.5"
handoff_detail = "high"
small_model_ready = "yes"
```

```specdrift
schema = 1
spec = ["/Users/braydon/projects/experiments/house/docs/superpowers/specs/2026-06-21-implement-the-adaptive-enphase-autonomous-controller-for-the-hou-spec.md"]
check = "does this task remain consistent with the end-state contract?"
```

```speedrift
modules = ["coredrift", "specdrift", "datadrift", "fixdrift", "yagnidrift"]
pre_task = "./.workgraph/drifts check --task aeac-14-integration-implementation --write-log --create-followups"
post_task = "./.workgraph/drifts check --task aeac-14-integration-implementation --write-log --create-followups"
```

```agencydrift
profile = "integration"
preferred_runtime = "agency"
fallback_runtime = "codexd"
```

Modify the simulator and integration harness narrowly so AEAC command intents can be consumed and verified without real Enphase hardware effects.

Read First:
- energy/src/simulator.py
- energy/src/integration_test.py
- energy/src/test_aeac_integration.py
- core/bus/proto_bus.py

Implementation Steps:
- Repair only simulator defects blocking AEAC integration, including undefined event/type names.
- Add deterministic command sink or event consumption for AEAC intents.
- Keep telemetry production separate from command consumption.
- Avoid broad simulator rewrite.

Edge Cases:
- Subscriber leakage across runs.
- Random simulator values make tests flaky.
- Existing run and run_fixed divergence.
- Weather simulator remains monitor-only.

Rollback:
Revert only AEAC-related simulator integration changes if cancelled; do not erase unrelated user prototype work.

Roborev: required

Small Model Ready: yes

Escalation Conditions:
- Simulator rewrite becomes necessary.
- Integration requires core bus change.
- Tests need production credentials.

Acceptance:
- Integration tests pass.
- Simulator defects required by AEAC are fixed narrowly.
- Command consumption remains simulator-only and no external IoT control is added.
' --model codex:default --after aeac-13-integration-tests
wg add --id aeac-15-scope-cleanup 'Run YAGNI, dead-code, typo, and boundary cleanup' --description '```wg-contract
schema = 1
mode = "core"
objective = "Run YAGNI, dead-code, typo, and boundary cleanup"
touch = ["energy/src/aeac/", "energy/src/simulator.py", ".workgraph/planforge/20260621-175434/aeac-yagni-cleanup.md"]
acceptance = ["No energy/src/aeint path exists.", "No external IoT control or predictive optimizer is introduced.", "No hidden property/finance imports exist.", "Cleanup artifact records any deferred issues."]
verify = ["test ! -e energy/src/aeint", "python3 -m unittest discover -s energy/src -p '"'"'*test*.py'"'"'"]
model_role = "cleanup-reviewer"
model_route = "codex:default"
model_tier = "standard"
model_fit = "risk=medium, complexity=shared_module, context=medium, verification=moderate"
model_escalation_route = "codex:gpt-5.5"
handoff_detail = "high"
small_model_ready = "yes"
```

```specdrift
schema = 1
spec = ["/Users/braydon/projects/experiments/house/docs/superpowers/specs/2026-06-21-implement-the-adaptive-enphase-autonomous-controller-for-the-hou-spec.md"]
check = "does this task remain consistent with the end-state contract?"
```

```speedrift
modules = ["coredrift", "archdrift", "yagnidrift", "fixdrift"]
pre_task = "./.workgraph/drifts check --task aeac-15-scope-cleanup --write-log --create-followups"
post_task = "./.workgraph/drifts check --task aeac-15-scope-cleanup --write-log --create-followups"
```

```agencydrift
profile = "cleanup"
preferred_runtime = "agency"
fallback_runtime = "codexd"
```

Review implementation for overbuild, unused paths, energy/src/aeint typo risk, hidden cross-module coupling, and unrelated simulator cleanup.

Read First:
- AGENTS.md
- energy/AGENTS.md
- energy/src/
- docs/superpowers/specs/2026-06-21-aeac-design.md

Implementation Steps:
- Search for aeint typo and forbidden cross-module imports.
- Remove only AEAC-created unused code.
- Record existing unrelated prototype issues without broad refactor.
- Run tests after cleanup.

Edge Cases:
- Existing user files are untracked.
- Nested module git directories complicate status.
- Simulator has unrelated defects not needed by AEAC.

Rollback:
Do not revert user changes; undo only cleanup edits made by this node.

Roborev: not required

Small Model Ready: yes

Escalation Conditions:
- Cleanup requires deleting user-created files.
- Unrelated refactor is needed to pass tests.

Acceptance:
- No energy/src/aeint path exists.
- No external IoT control or predictive optimizer is introduced.
- No hidden property/finance imports exist.
- Cleanup artifact records any deferred issues.
' --model codex:default --after aeac-14-integration-implementation
wg add --id aeac-16-review-gate 'Run roborev and bounded adversarial safety review' --description '```wg-contract
schema = 1
mode = "core"
objective = "Run roborev and bounded adversarial safety review"
touch = [".workgraph/planforge/20260621-175434/review-closeout.md"]
acceptance = ["Roborev results or unavailability are recorded.", "Adversarial review runs no more than two rounds.", "High-severity findings are fixed or block handoff.", "Advisory findings are recorded with follow-up owner."]
verify = ["test -s .workgraph/planforge/20260621-175434/review-closeout.md"]
model_role = "bounded-reviewer"
model_route = "codex:default"
model_tier = "standard"
model_fit = "risk=high, complexity=shared_module, context=large, verification=moderate"
model_escalation_route = "codex:gpt-5.5"
handoff_detail = "high"
small_model_ready = "yes"
```

```specdrift
schema = 1
spec = ["/Users/braydon/projects/experiments/house/docs/superpowers/specs/2026-06-21-implement-the-adaptive-enphase-autonomous-controller-for-the-hou-spec.md"]
check = "does this task remain consistent with the end-state contract?"
```

```speedrift
modules = ["coredrift", "reviewdrift", "fixdrift", "yagnidrift", "agencydrift"]
pre_task = "./.workgraph/drifts check --task aeac-16-review-gate --write-log --create-followups"
post_task = "./.workgraph/drifts check --task aeac-16-review-gate --write-log --create-followups"
```

```agencydrift
profile = "review"
preferred_runtime = "agency"
fallback_runtime = "codexd"
```

Run required reviews focused on Enphase endpoint overclaims, fail-safe behavior, oscillation prevention, command safety, and module boundaries.

Read First:
- .workgraph/planforge/20260621-175434/enphase-capability-audit.md
- .workgraph/planforge/20260621-175434/aeac-yagni-cleanup.md
- docs/superpowers/specs/2026-06-21-aeac-design.md

Implementation Steps:
- Run roborev for AEAC changes if available.
- Run adversarial review bounded to safety, API overclaims, oscillation, and coupling.
- Create fix tasks for actionable findings.
- Stop after two rounds or when no high-severity findings remain.

Edge Cases:
- Roborev daemon unavailable.
- Reviewer asks for V1 scope expansion.
- Finding depends on unavailable Enphase docs.
- Same failure repeats twice.

Rollback:
Do not revert code during review; create focused fix tasks or block handoff.

Roborev: required

Small Model Ready: yes

Escalation Conditions:
- High-severity review finding remains.
- Endpoint capability is disputed.
- Review requests live hardware validation.

Acceptance:
- Roborev results or unavailability are recorded.
- Adversarial review runs no more than two rounds.
- High-severity findings are fixed or block handoff.
- Advisory findings are recorded with follow-up owner.
' --model codex:default --after aeac-15-scope-cleanup
wg add --id aeac-17-handoff 'Final verification and handoff' --description '```wg-contract
schema = 1
mode = "core"
objective = "Final verification and handoff"
touch = [".workgraph/planforge/20260621-175434/final-handoff.md"]
acceptance = ["Final verification commands pass or failures are explicitly recorded.", "Residual risks and unsupported Enphase capabilities are documented.", "No commit or push occurs without separate approval."]
verify = ["python3 -m py_compile core/bus/proto_bus.py energy/src/*.py", "python3 -m unittest discover -s energy/src -p '"'"'*test*.py'"'"'", "python3 energy/src/integration_test.py"]
model_role = "handoff-verifier"
model_route = "codex:default"
model_tier = "standard"
model_fit = "risk=medium, complexity=shared_module, context=medium, verification=strong"
model_escalation_route = "codex:gpt-5.5"
handoff_detail = "high"
small_model_ready = "yes"
```

```specdrift
schema = 1
spec = ["/Users/braydon/projects/experiments/house/docs/superpowers/specs/2026-06-21-implement-the-adaptive-enphase-autonomous-controller-for-the-hou-spec.md"]
check = "does this task remain consistent with the end-state contract?"
```

```speedrift
modules = ["coredrift", "specdrift", "reviewdrift", "fixdrift"]
pre_task = "./.workgraph/drifts check --task aeac-17-handoff --write-log --create-followups"
post_task = "./.workgraph/drifts check --task aeac-17-handoff --write-log --create-followups"
```

```agencydrift
profile = "handoff"
preferred_runtime = "agency"
fallback_runtime = "codexd"
```

Run final scoped verification, record residual risks, and hand off without committing or pushing unless separately authorized.

Read First:
- .workgraph/planforge/20260621-175434/review-closeout.md
- .workgraph/planforge/20260621-175434/enphase-capability-audit.md
- git status --short output

Implementation Steps:
- Run compile, unit, and integration commands.
- Record pass/fail output in final-handoff.md.
- Summarize unsupported capabilities and future work.
- Ask before commit or push.

Edge Cases:
- Integration cannot run because simulator requires repair outside scope.
- Workgraph service unavailable.
- Residual risk requires user decision.

Rollback:
If handoff fails, create fix-loop tasks rather than reverting unrelated work.

Roborev: required

Small Model Ready: yes

Escalation Conditions:
- Final verification fails twice.
- Commit or push requested without clear scope.
- Residual safety risk remains high.

Acceptance:
- Final verification commands pass or failures are explicitly recorded.
- Residual risks and unsupported Enphase capabilities are documented.
- No commit or push occurs without separate approval.
' --model codex:default --after aeac-16-review-gate
