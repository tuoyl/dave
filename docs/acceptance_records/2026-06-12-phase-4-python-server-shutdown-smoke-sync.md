# Phase 4 Python Server Shutdown Smoke Sync

## Context

- Date: 2026-06-12
- Branch: `revive/refactor-foundation`
- Scope: Keep process-close classifier acceptance notes aligned with the real
  Electron Python-server shutdown smoke coverage.

## Changes Made

- Added Electron smoke-runner meta-tests requiring `smoke-python-server` to
  remain in the default Phase 4 smoke set with `usesPythonCommand: true`.
- Added a contract that the Python-server smoke script continues to check that
  the server port no longer responds after Electron-triggered shutdown.
- Updated the original process-close classifier acceptance record so its
  resolved full-startup/shutdown smoke gap points at the Python-server smoke
  record.

## Compatibility Impact

Affected workflows:

- Phase 4 Electron smoke-runner tests.
- Process-close and Python-server shutdown smoke acceptance documentation.

Behavior changed:

- Runtime behavior is unchanged.
- The default smoke-runner test suite now fails if the Python-server shutdown
  smoke falls out of the aggregate Phase 4 smoke set or stops checking port
  closure.

## Tests And Checks

Commands run:

```bash
node src/main/js/electron/test/electron_phase4_smoke_runner.test.js
npm --prefix src/main/js/electron test -- --runInBand
```

Results:

- Focused smoke-runner contract: `electron_phase4_smoke_runner tests passed`.
- Full Electron default test runner: `electron test runner passed`.

## Known Gaps

- This does not execute `smoke-python-server` directly. That command still
  requires `DAVE_PYTHON_COMMAND` to point at the DAVE development Python.
- Packaged-app shutdown validation remains release-phase work.
