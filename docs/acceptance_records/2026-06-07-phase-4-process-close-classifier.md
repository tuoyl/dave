# Phase 4 Process Close Classifier Slice

## Context

- Date: 2026-06-07
- Branch: `revive/refactor-foundation`
- Scope: Make Electron Python/env process close handling testable.

## Changes Made

- Added `classifyProcessClose` to `server_runtime.js`.
- Updated `main.js` to use the classifier when a Python/env child process exits.
- Added Node tests for clean shutdown, post-connection shutdown, environment
  creation failure, launch failure, and post-start connection loss.

## Compatibility Impact

Affected workflows:

- Electron shutdown and server failure UI messages.
- Environment creation failure UI messages.
- Connection-lost handling after the Python server exits.

Behavior changed:

- The existing messages and connection-lost decisions are preserved.
- The close-handler decision tree is now covered by pure Node tests.

## Tests And Checks

Commands run:

```bash
node --check src/main/js/electron/server_runtime.js
node --check src/main/js/electron/main.js
npm --prefix src/main/js/electron test
npm --prefix src/main/js/electron run check-electron-runtime
npm --prefix src/main/js/electron run smoke-preload
```

Results:

- Node syntax checks: passed.
- Electron helper tests: `server_runtime tests passed`; `http_client tests passed`; `port_checker tests passed`; `electron_config tests passed`; `electron_test_env tests passed`.
- `check-electron-runtime`: passed.
- `smoke-preload`: passed.

## Residual Risk

- A later Phase 4 slice added full Electron startup and shutdown smoke coverage
  against the Python server; see
  `2026-06-07-phase-4-electron-python-server-smoke.md`.
- Packaged-app shutdown behavior still needs release-phase validation on target
  platforms.
