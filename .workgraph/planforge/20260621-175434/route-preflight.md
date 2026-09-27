# AEAC Route Preflight

Timestamp: 2026-06-21

## Registry Route Check

Confirmed Codex CLI routes in `/Users/braydon/projects/experiments/paia-agent-runtime/config/cognition-presets.toml`:

- `codex:gpt-5.4-mini` maps to `workgraph.codex_cli_fast`
- `codex:gpt-5.5` maps to `workgraph.codex_cli_premium`

`codex:default` is not declared as a literal registry route name. The only approved Codex CLI standard route present is `workgraph.codex_cli_standard`, which is the safest explicit mapping for `codex:default`.

No explicit Codexd registry route entries were found in the central registry snapshot. Do not substitute Codexd silently.

## Workgraph Status

Observed state:

- `wg status` -> `Service: stopped`
- `wg status` -> `Dispatcher: max=8, executor=codex, model=default, poll=5s`
- `wg status` -> `Agents: none`
- `wg ready` -> `Error: WG not initialized. Run 'wg init' first.`
- `driftdriver --dir /Users/braydon/projects/experiments/house --json speedriftd status --refresh` -> `FileNotFoundError: Workgraph not found from: /Users/braydon/projects/experiments/house`

Interpretation:

- Registry route names are confirmed or mapped without provider/model substitution.
- Workgraph is not ready for implementation nodes yet.
- `wg init` and/or `wg service start` is required before execution can proceed.

## Drift Check

Pre-task drift check ran with yellow warnings only:

- `scope_drift`: 2 files outside touch globs
- `spec_not_updated`: non-spec files changed but no spec/doc files changed

These warnings are advisory for this preflight node and do not change the route mapping above.

## Active Agents

`tmux list-sessions` shows active House sessions, and `tmux-monitor status --all` reports two House agents attached to this repo. No collision or forced handoff was required, but the active-agent presence was recorded.

## Conclusion

The registry route check passed with explicit mapping:

- `codex:gpt-5.4-mini` -> `workgraph.codex_cli_fast`
- `codex:default` -> `workgraph.codex_cli_standard` by explicit inference, not silent substitution
- `codex:gpt-5.5` -> `workgraph.codex_cli_premium`

Execution should stop at preflight until the Workgraph service is initialized and started.
