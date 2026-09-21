@../../claude-workspace/memories/base/interaction-style.md
@../../claude-workspace/memories/base/core-principles.md
@../../claude-workspace/memories/base/code-standards.md
@../../claude-workspace/memories/base/version-control.md
@../../claude-workspace/memories/workflows/tdd.md
@../../claude-workspace/memories/workflows/llm-driven-development.md
@../../claude-workspace/memories/workflows/rifts.md

# House Digital Twin

Project context for agents working on the House ecosystem.

## Purpose

Build a modular home Digital Twin that coordinates energy, property, finance, and core orchestration signals to improve household efficiency, cost, safety, and situational awareness.

## Current Phase

Early bootstrap and design. Prefer discussion, brainstorming, and clear module contracts before implementation.

## Modules

- `core`: lightweight event routing, module registry, and shared contracts.
- `energy`: solar, battery, demand, weather, and tariff-aware optimization.
- `finance`: home expense auditing and total cost of ownership analysis.
- `property`: maintenance, physical assets, sensors, security, and environmental state.

## Working Rules

- Use the brainstorming superpower before new feature/module work.
- Keep module state and logic isolated unless a shared boundary is explicitly designed.
- Treat the event bus as transient coordination, not historical storage.
- Prefer explicit data contracts and provenance over informal string matching or hidden coupling.
- Do not optimize one module at the expense of the root House North Star.

## Tech Notes

- Runtime may vary by module: Node.js, Python, or shell as appropriate.
- Persistence should be module-local until a shared store is designed.
- Finance integrations should align with TillerHQ / Founder Finance boundaries.

<!-- driftdriver-claude:start -->
## Speedrift Ecosystem

**Speedrift** is the development quality system across this workspace. It combines
[Workgraph](https://github.com/graphwork/workgraph) (task spine) with
[Driftdriver](https://github.com/dbmcco/driftdriver) (drift orchestrator) to keep
code, specs, and intent in sync without hard-blocking work.

Use `/speedrift` (or `/rifts`) to invoke the full protocol skill.

### Quick Reference

```bash
# Drift-check a task (run at start + before completion)
./.workgraph/drifts check --task <id> --write-log --create-followups

# Ecosystem dashboard (40+ repos, pressure scores, action queue)
# Local:     http://127.0.0.1:8777/
# Tailscale: http://100.77.214.44:8777/

# Create tasks with current wg flags (add creates a draft; publish activates it)
wg add "Title" --after <dep-id> -d "## Validation
- [ ] test command passes"
wg publish <task-id> --only

# Attractor loop — check convergence status or run convergence
driftdriver attractor status --json
driftdriver attractor run --json
```

### Runtime Authority
- Workgraph is the task/dependency source of truth. `speedriftd` is the repo-local supervisor.
- Sessions default to `observe`. Do not use `wg service start` as a generic kickoff.
- Refresh state: `driftdriver --dir "$PWD" --json speedriftd status --refresh`
- Arm repo: `driftdriver --dir "$PWD" speedriftd status --set-mode supervise --lease-owner <agent> --reason "reason"`
- Disarm: `driftdriver --dir "$PWD" speedriftd status --set-mode observe --release-lease --reason "done"`

### Attractor Loop (Convergence Engine)
- Each repo declares a target attractor in `drift-policy.toml`: `onboarded` → `production-ready` → `hardened`
- The loop runs diagnose → plan → execute → re-diagnose until convergence or circuit breaker
- Circuit breakers: max 3 passes, plateau detection (2 consecutive no-improvement), task budget cap (30)
- Bundles (reusable fix templates) are matched to findings automatically; unmatched findings escalate
- Check status: `driftdriver attractor status --json`
- Run convergence: `driftdriver attractor run --json`

### What Happens Automatically
- **Drift task guard**: follow-up tasks are deduped + capped at 3 per lane per repo
- **Attractor convergence**: repos are driven toward their declared target state via the attractor loop
- **Notifications**: significant findings alert via terminal/webhook/wg-notify
- **Prompt evolution**: recurring drift patterns trigger `wg evolve` to teach agents
- **Outcome learning**: resolution rates feed back into notification significance scoring
<!-- driftdriver-claude:end -->
