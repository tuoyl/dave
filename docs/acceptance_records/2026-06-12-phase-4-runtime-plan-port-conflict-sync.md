# Phase 4 Runtime Plan Port Conflict Sync

## Context

- Date: 2026-06-12
- Branch: `revive/refactor-foundation`
- Scope: Keep Phase 4 runtime-plan acceptance notes aligned with the current
  smoke harness coverage.

## Changes Made

- Updated the original Electron runtime-plan acceptance record so it no longer
  lists port-conflict smoke coverage as future work.
- Added a smoke-runner regression assertion that `smoke-port-conflict` remains
  in the default Phase 4 smoke set and continues to point at
  `electron_port_conflict_smoke.test.js`.

## Compatibility Impact

Affected workflows:

- Phase 4 acceptance documentation.
- Electron smoke-runner contract tests.

Behavior changed:

- Runtime behavior is unchanged.
- The smoke-runner unit test now fails if the port-conflict smoke test is
  removed from the default Phase 4 aggregate by accident.

## Tests And Checks

Commands run:

```bash
node src/main/js/electron/test/electron_phase4_smoke_runner.test.js
npm --prefix src/main/js/electron test -- --runInBand
```

Results:

- Focused smoke-runner contract: `electron_phase4_smoke_runner tests passed`.
- Full Electron test runner: `electron test runner passed`.

## Residual Risk

- This does not add new browser-level UI interaction coverage. It only protects
  the existing port-conflict smoke command from falling out of the default
  Phase 4 smoke set.
