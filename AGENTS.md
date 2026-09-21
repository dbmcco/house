# AGENTS.md

- Scope: Applies to this repository subtree.
- Precedence: Deeper `AGENTS.md` files override this file. System, developer, and user prompts take precedence.
- Purpose: Agent guidance for the House Digital Twin ecosystem.
- Practices: Keep edits minimal and scoped; preserve module boundaries; discuss and design before building new behavior.
- Validation: Documentation-only changes require clarity review. Code changes should use precise repo/module checks relevant to the changed module.

## Planning Gate

- For brainstorm, design, architecture, feature, or module work, read and follow `/Users/braydon/.superpowers/skills/brainstorming/SKILL.md` before implementation.
- Do not implement, scaffold, edit code, commit, or push feature work until the design direction is approved.
- If the user says “brainstorm,” “discuss,” “design,” “use superpowers,” or “we are not building,” stop implementation and return to design discussion.

## Application Boundary

This repo owns the House Digital Twin ecosystem: a modular home orchestration system that synchronizes domestic operations, energy, finance, property state, and situational awareness.

Each subdirectory is a bounded module with its own domain, state, and purpose. Keep module-local logic inside the module unless a shared contract is explicitly designed.

## Top-Level North Star

**The Ecosystem Orchestrator**

> To orchestrate a unified, event-driven Digital Twin that synchronizes domestic operations, maximizes resource efficiency (energy, finance, time), and provides total situational awareness for the home ecosystem.

## Working Rules

- Keep the event bus transient; do not use it as historical storage.
- Prefer explicit events and module contracts over cross-module imports or hidden coupling.
- Keep persistence local to the owning module unless a shared storage boundary is designed.
- Preserve alignment between root ecosystem purpose and each module’s North Star.

<!-- driftdriver-codex:start -->
## Speedrift Ecosystem

**Speedrift** is the development quality system across this workspace. It combines
[Workgraph](https://github.com/graphwork/workgraph) (task spine) with
[Driftdriver](https://github.com/dbmcco/driftdriver) (drift orchestrator) to keep
code, specs, and intent in sync without hard-blocking work.

### Quick Reference

```bash
# Drift-check a task (run at start + before completion)
./.workgraph/drifts check --task <id> --write-log --create-followups

# Ecosystem dashboard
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

### Lifecycle Hooks
- Session start: `./.workgraph/handlers/session-start.sh --cli pi`
- Task claimed: `./.workgraph/handlers/task-claimed.sh --cli pi`
- Before completion: `./.workgraph/handlers/task-completing.sh --cli pi`
- On error: `./.workgraph/handlers/agent-error.sh --cli pi`

### Runtime Authority
- Workgraph is the task/dependency source of truth. `speedriftd` is the repo-local supervisor.
- Sessions default to `observe`. Do not use `wg service start` as a generic kickoff.
- Refresh state: `driftdriver --dir "$PWD" --json speedriftd status --refresh`
- Arm repo: `driftdriver --dir "$PWD" speedriftd status --set-mode supervise --lease-owner <agent> --reason "reason"`
- Disarm: `driftdriver --dir "$PWD" speedriftd status --set-mode observe --release-lease --reason "done"`

### Attractor Loop (Convergence Engine)
- Each repo declares a target attractor in `drift-policy.toml`: `onboarded` → `production-ready` → `hardened`
- The loop runs diagnose → plan → execute → re-diagnose until convergence or circuit breaker
- Circuit breakers: max 3 passes, plateau detection, task budget cap (30)
- Bundles (reusable fix templates) are matched to findings automatically; unmatched findings escalate
- Check status: `driftdriver attractor status --json`
- Run convergence: `driftdriver attractor run --json`

### What Happens Automatically
- **Drift task guard**: follow-up tasks are deduped + capped at 3 per lane per repo
- **Attractor convergence**: repos are driven toward their declared target state via the attractor loop
- **Notifications**: significant findings alert via terminal/webhook/wg-notify
- **Prompt evolution**: recurring drift patterns trigger `wg evolve` to teach agents
- **Outcome learning**: resolution rates feed back into notification significance scoring
<!-- driftdriver-codex:end -->
