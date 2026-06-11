# Phase 4 Preload IPC Event Allowlist

Date: 2026-06-11

## Scope

- Restricted `window.daveElectron.send(eventName)` to a preload-owned IPC event allowlist.
- Preserved all current first-party renderer events:
  - `connectedToServer`
  - `disableLogError`
  - `enableLogError`
  - `onBrowserReady`
  - `relaunchServer`
- Preserved the preload smoke-test events needed by the Electron smoke harness.
- Added Node tests that verify supported events pass and unsupported events are rejected before reaching `ipcRenderer.send`.
- Added a frontend contract test that scans first-party renderer IPC event usage and verifies every event is present in the preload allowlist.

## Verification

```bash
node --check src/main/js/electron/preload_bridge.js
node --check src/main/js/electron/test/preload_bridge.test.js
node src/main/js/electron/test/preload_bridge.test.js
python -m py_compile src/test/python/test/api/test_frontend_contract.py
npm --prefix src/main/js/electron test
conda run -n dave-dev python -m pytest src/test/python/test/api/test_frontend_contract.py -q
npm --prefix src/main/js/electron run smoke-preload
npm --prefix src/main/js/electron run smoke-config-error
npm --prefix src/main/js/electron run smoke-app-startup
npm --prefix src/main/js/electron run smoke-port-conflict
DAVE_PYTHON_COMMAND=/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python npm --prefix src/main/js/electron run smoke-python-server
pgrep -af "electron_config_error_smoke|electron_python_server_smoke|electron_port_conflict_smoke|electron_app_startup_smoke|preload_smoke_main|server.py .*dave-electron|src/main/js/electron/node_modules/electron/dist/Electron.app"
git diff --check
```

Results:

- Preload bridge syntax and unit checks passed.
- `python -m py_compile src/test/python/test/api/test_frontend_contract.py`: passed.
- `npm --prefix src/main/js/electron test`: passed.
- `conda run -n dave-dev python -m pytest src/test/python/test/api/test_frontend_contract.py -q`: 38 passed, 2 warnings.
- `npm --prefix src/main/js/electron run smoke-preload`: passed.
- `npm --prefix src/main/js/electron run smoke-config-error`: passed.
- `npm --prefix src/main/js/electron run smoke-app-startup`: passed.
- `npm --prefix src/main/js/electron run smoke-port-conflict`: passed.
- `DAVE_PYTHON_COMMAND=/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python npm --prefix src/main/js/electron run smoke-python-server`: passed.
- Residual-process check returned no matching Electron or DAVE Python server processes.
- `git diff --check`: passed.

## Known Gaps

- This still exposes a small event-sending bridge to the renderer; a later Electron upgrade can move to more specific preload methods per action.
- Packaged-app validation remains part of the release and distribution phase.
