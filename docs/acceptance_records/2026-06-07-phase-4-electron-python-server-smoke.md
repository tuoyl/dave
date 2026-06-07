# Phase 4 Electron Python Server Smoke Slice

## Context

- Date: 2026-06-07
- Branch: `revive/refactor-foundation`
- Scope: Add a real Electron smoke harness that launches and shuts down the
  Python server process.

## Changes Made

- Added `test/electron_python_server_smoke.test.js`.
- Added `npm run smoke-python-server`.
- Added `DAVE_ELECTRON_SMOKE_EXIT_AFTER_LOAD=1`, a test-only hook that uses the
  existing `stop()` path after the main window finishes loading.
- Updated the testing harness to document `smoke-python-server` and its
  `DAVE_PYTHON_COMMAND` requirement.

## Compatibility Impact

Affected workflows:

- Electron smoke-test workflow.
- Electron startup in test environments that set
  `DAVE_ELECTRON_SMOKE_EXIT_AFTER_LOAD=1`.

Behavior changed:

- Normal Electron startup behavior is unchanged.
- Test runs can now exercise Python child-process launch, server connection,
  main-window load, schema loading, one plot request, one timing/lightcurve
  request, Electron-triggered shutdown, and post-shutdown port closure.

## Tests And Checks

Commands run:

```bash
node --check src/main/js/electron/test/electron_python_server_smoke.test.js
node --check src/main/js/electron/main.js
python -m json.tool src/main/js/electron/package.json
npm --prefix src/main/js/electron test
npm --prefix src/main/js/electron run check-electron-runtime
npm --prefix src/main/js/electron run smoke-preload
npm --prefix src/main/js/electron run smoke-app-startup
DAVE_PYTHON_COMMAND=/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python npm --prefix src/main/js/electron run smoke-python-server
```

Results:

- Syntax and JSON checks: passed.
- Electron helper tests: `server_runtime tests passed`; `http_client tests passed`; `port_checker tests passed`; `electron_config tests passed`; `electron_test_env tests passed`.
- `check-electron-runtime`: passed.
- `smoke-preload`: passed.
- `smoke-app-startup`: passed.
- `smoke-python-server`: passed with
  `DAVE_PYTHON_COMMAND=/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python`.

## Residual Risk

- The smoke uses a local development Python executable supplied by
  `DAVE_PYTHON_COMMAND`. CI still needs to provision and pass the selected
  Python environment path explicitly.
- The smoke verifies backend workflow responses through the launched server. It
  does not yet drive the full browser UI controls for file selection and plot
  interaction.
