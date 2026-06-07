# Phase 4 External Server Connection Slice

## Context

- Date: 2026-06-07
- Branch: `revive/refactor-foundation`
- Scope: Fix Electron behavior when DAVE is configured to connect to an
  already-running server instead of launching Python or an environment script.

## Changes Made

- Added `shouldCheckPortBeforeLaunch` and `shouldAttemptServerConnection` to
  `server_runtime.js`.
- Updated `main.js` so the disabled launch mode skips the pre-launch port
  conflict check and allows `connectToServer()` to poll the configured
  `pythonUrl`.
- Kept local Python/environment launch modes using the existing port-conflict
  check before spawning a child process.
- Added Node tests for port-check and connection-attempt decisions.

## Compatibility Impact

Affected workflows:

- Electron startup with both `python.enabled=false` and
  `environment.enabled=false`.
- Future smoke tests that attach the GUI to a test HTTP server.

Behavior changed:

- Disabled launch mode now does what its existing log message claimed: it
  connects to the configured server URL without treating the port as a conflict.
- Local Python/environment launches still report a port conflict before spawn.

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

- This fixes the decision path and pure helper coverage. A full Electron app
  startup smoke test should still launch the GUI against a controlled HTTP
  server and verify the splash-to-main transition.
