# Phase 4 Electron Port Conflict Smoke Slice

## Context

- Date: 2026-06-07
- Branch: `revive/refactor-foundation`
- Scope: Add a real Electron smoke harness for the port-conflict startup path.

## Changes Made

- Added `test/electron_port_conflict_smoke.test.js`.
- Added `npm run smoke-port-conflict`.
- Added `DAVE_ELECTRON_SMOKE_EXIT_ON_ERROR=1`, a test-only hook that logs and
  exits when the main process sends a splash/UI error.
- Updated the testing harness to document the new port-conflict smoke command.

## Compatibility Impact

Affected workflows:

- Electron smoke-test workflow.
- Electron startup in test environments that set
  `DAVE_ELECTRON_SMOKE_EXIT_ON_ERROR=1`.

Behavior changed:

- Normal Electron startup behavior is unchanged.
- Test runs can now verify the real port-conflict path reaches
  `sendErrorToWindow`.

## Tests And Checks

Commands run:

```bash
node --check src/main/js/electron/test/electron_port_conflict_smoke.test.js
node --check src/main/js/electron/main.js
python -m json.tool src/main/js/electron/package.json
npm --prefix src/main/js/electron test
npm --prefix src/main/js/electron run check-electron-runtime
npm --prefix src/main/js/electron run smoke-preload
npm --prefix src/main/js/electron run smoke-app-startup
npm --prefix src/main/js/electron run smoke-port-conflict
DAVE_PYTHON_COMMAND=/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python npm --prefix src/main/js/electron run smoke-python-server
```

Results:

- Syntax and JSON checks: passed.
- Electron helper tests: `server_runtime tests passed`; `http_client tests passed`; `port_checker tests passed`; `electron_config tests passed`; `electron_test_env tests passed`.
- `check-electron-runtime`: passed.
- `smoke-preload`: passed.
- `smoke-app-startup`: passed.
- `smoke-port-conflict`: passed.
- `smoke-python-server`: passed with
  `DAVE_PYTHON_COMMAND=/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python`.

Additional finding:

- The first `smoke-port-conflict` run exposed that `PortChecker` missed a port
  occupied only on `127.0.0.1`. The checker now probes IPv4 loopback and the
  default bind path before declaring a port available.

## Residual Risk

- This validates that the main process reports the port conflict through the
  splash error path. It does not inspect the rendered splash HTML visually.
