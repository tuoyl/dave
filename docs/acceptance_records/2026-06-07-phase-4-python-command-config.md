# Phase 4 Python Command Config Slice

## Context

- Date: 2026-06-07
- Branch: `revive/refactor-foundation`
- Scope: Make the Electron Python server executable configurable.

## Changes Made

- Added optional `python.command` normalization in `electron_config.js`.
- Updated `main.js` to pass the configured Python command into
  `ServerRuntime.buildServerLaunchPlan`.
- Added Node tests proving the command is read from config and used in the
  Python launch plan.

## Compatibility Impact

Affected workflows:

- Electron startup when launching the Python server directly.
- Future Python server launch smoke tests that need a specific environment
  Python executable.

Behavior changed:

- Existing configs without `python.command` still launch `python`.
- Configs with `python.command` launch that executable while keeping the same
  server arguments and URL behavior.

## Tests And Checks

Commands run:

```bash
node --check src/main/js/electron/electron_config.js
node --check src/main/js/electron/server_runtime.js
node --check src/main/js/electron/main.js
npm --prefix src/main/js/electron test
npm --prefix src/main/js/electron run check-electron-runtime
npm --prefix src/main/js/electron run smoke-preload
npm --prefix src/main/js/electron run smoke-app-startup
```

Results:

- Node syntax checks: passed.
- Electron helper tests: `server_runtime tests passed`; `http_client tests passed`; `port_checker tests passed`; `electron_config tests passed`; `electron_test_env tests passed`.
- `check-electron-runtime`: passed.
- `smoke-preload`: passed.
- `smoke-app-startup`: passed.

## Residual Risk

- Real Python server launch coverage is now provided by
  `2026-06-07-phase-4-electron-python-server-smoke.md`, and the Phase 4 smoke
  runner includes `smoke-python-server` as a default check.
