# Phase 4 Electron App Startup Smoke Slice

## Context

- Date: 2026-06-07
- Branch: `revive/refactor-foundation`
- Scope: Add a real Electron app startup smoke harness for external-server
  mode.

## Changes Made

- Added `test/electron_app_startup_smoke.test.js`.
- Added `npm run smoke-app-startup`.
- The smoke runner:
  - starts a controlled local HTTP server on a temporary port;
  - writes a temporary Electron config file with Python and environment launch
    disabled;
  - starts the real Electron app entry point with `DAVE_ELECTRON_CONFIG_PATH`;
  - hides the Electron window using `DAVE_ELECTRON_HIDE_WINDOW=1`;
  - verifies two root requests: the readiness probe and the BrowserWindow load.
- Updated the testing harness to document the new app startup smoke command.

## Compatibility Impact

Affected workflows:

- Electron smoke-test workflow.
- Electron startup in test environments that set `DAVE_ELECTRON_HIDE_WINDOW=1`.

Behavior changed:

- Normal Electron startup behavior is unchanged.
- Test runs can hide the Electron window without changing production config.

## Tests And Checks

Commands run:

```bash
node --check src/main/js/electron/test/electron_app_startup_smoke.test.js
node --check src/main/js/electron/main.js
python -m json.tool src/main/js/electron/package.json
npm --prefix src/main/js/electron test
npm --prefix src/main/js/electron run check-electron-runtime
npm --prefix src/main/js/electron run smoke-preload
npm --prefix src/main/js/electron run smoke-app-startup
```

Results:

- Syntax and JSON checks: passed.
- Electron helper tests: `server_runtime tests passed`; `http_client tests passed`; `port_checker tests passed`; `electron_config tests passed`; `electron_test_env tests passed`.
- `check-electron-runtime`: passed.
- `smoke-preload`: passed.
- `smoke-app-startup`: passed.

## Residual Risk

- This validates the external-server startup path. A later smoke should launch
  the real Python server process and verify shutdown stops the child process.
