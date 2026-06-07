# Phase 4 Preload Context Bridge Slice

## Context

- Date: 2026-06-07
- Branch: `revive/refactor-foundation`
- Scope: Prepare the preload bridge for modern Electron context isolation while
  keeping the current Electron 1.8 runtime working.

## Changes Made

- Added `preload_bridge.js` with testable helpers for creating and installing
  the `window.daveElectron` bridge.
- Updated `preload.js` to use `contextBridge.exposeInMainWorld` when available.
- Kept a fallback assignment to `window.daveElectron` for legacy Electron
  versions without `contextBridge`.
- Added `test/preload_bridge.test.js`.
- Added preload bridge syntax and unit checks to `npm test`.

## Compatibility Impact

Affected workflows:

- Electron preload bridge.
- Renderer calls to `window.daveElectron.send`.
- Renderer clipboard calls through `window.daveElectron.copyToClipboard`.

Behavior changed:

- Current Electron 1.8 behavior is preserved through the fallback path.
- Future modern Electron runtimes can expose the same API through
  `contextBridge`.

## Tests And Checks

Commands run:

```bash
node --check src/main/js/electron/preload_bridge.js
node --check src/main/js/electron/preload.js
npm --prefix src/main/js/electron test
npm --prefix src/main/js/electron run check-electron-runtime
npm --prefix src/main/js/electron run smoke-preload
npm --prefix src/main/js/electron run smoke-app-startup
npm --prefix src/main/js/electron run smoke-port-conflict
DAVE_PYTHON_COMMAND=/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python npm --prefix src/main/js/electron run smoke-python-server
```

Results:

- Syntax checks: passed.
- Electron helper tests: `server_runtime tests passed`; `http_client tests passed`; `port_checker tests passed`; `electron_config tests passed`; `electron_test_env tests passed`; `preload_bridge tests passed`.
- `check-electron-runtime`: passed.
- `smoke-preload`: passed.
- `smoke-app-startup`: passed.
- `smoke-port-conflict`: passed.
- `smoke-python-server`: passed with
  `DAVE_PYTHON_COMMAND=/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python`.

## Residual Risk

- The BrowserWindow still does not enable `contextIsolation` because the current
  legacy Electron runtime does not provide a modern context bridge environment.
  A later dedicated Electron upgrade should enable `contextIsolation` and rerun
  all smoke gates.
