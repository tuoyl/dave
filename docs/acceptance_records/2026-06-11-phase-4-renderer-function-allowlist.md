# Phase 4 Renderer Function Allowlist

Date: 2026-06-11

## Scope

- Added `ALLOWED_RENDERER_FUNCTIONS` to `server_runtime.js`.
- Updated `buildRendererFunctionCall(functionName, args)` to reject syntactically valid but unsupported renderer function names.
- Preserved current Electron main-process renderer calls:
  - `connectionLost`
  - `logDebug`
  - `logErr`
  - `logError`
  - `logInfo`
  - `logWarn`
  - `setProgress`
  - `showAboutDialog`
  - `showError`
- Added Node coverage for allowed calls, invalid names, and unsupported function names.
- Added a frontend contract test that checks direct `main.js` renderer function calls against the `server_runtime` allowlist.

## Verification

```bash
node --check src/main/js/electron/server_runtime.js
node --check src/main/js/electron/test/server_runtime.test.js
node src/main/js/electron/test/server_runtime.test.js
python -m py_compile src/test/python/test/api/test_frontend_contract.py
npm --prefix src/main/js/electron test
conda run -n dave-dev python -m pytest src/test/python/test/api/test_frontend_contract.py -q
npm --prefix src/main/js/electron run smoke-preload
npm --prefix src/main/js/electron run smoke-app-startup
npm --prefix src/main/js/electron run smoke-config-error
npm --prefix src/main/js/electron run smoke-port-conflict
DAVE_PYTHON_COMMAND=/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python npm --prefix src/main/js/electron run smoke-python-server
pgrep -af "electron_config_error_smoke|electron_python_server_smoke|electron_port_conflict_smoke|electron_app_startup_smoke|preload_smoke_main|server.py .*dave-electron|src/main/js/electron/node_modules/electron/dist/Electron.app"
git diff --check
```

Results:

- `server_runtime` syntax and unit checks passed.
- `python -m py_compile src/test/python/test/api/test_frontend_contract.py`: passed.
- `npm --prefix src/main/js/electron test`: passed.
- `conda run -n dave-dev python -m pytest src/test/python/test/api/test_frontend_contract.py -q`: 39 passed, 2 warnings.
- `npm --prefix src/main/js/electron run smoke-preload`: passed.
- `npm --prefix src/main/js/electron run smoke-app-startup`: passed.
- `npm --prefix src/main/js/electron run smoke-config-error`: passed.
- `npm --prefix src/main/js/electron run smoke-port-conflict`: passed.
- `DAVE_PYTHON_COMMAND=/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python npm --prefix src/main/js/electron run smoke-python-server`: passed.
- Residual-process check returned no matching Electron or DAVE Python server processes.
- `git diff --check`: passed.

## Known Gaps

- The main process still uses `executeJavaScript`; this slice narrows the function surface but does not replace it with explicit IPC-to-renderer messages.
- A later frontend/Electron modernization slice should replace these global renderer calls with dedicated preload methods after the Electron dependency upgrade.
