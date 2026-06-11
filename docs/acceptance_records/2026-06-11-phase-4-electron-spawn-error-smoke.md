# Phase 4 Electron Spawn Error Smoke

Date: 2026-06-11

## Scope

- Added `ServerRuntime.classifyProcessSpawnError(error, processName)` to make child-process spawn failures testable.
- Updated Electron `main.js` to listen for Python/environment child-process `error` events.
- Preserved the existing splash error message shape while logging the concrete spawn error detail.
- Added `smoke-spawn-error`, a real Electron smoke test that starts the app with an invalid Python command and verifies the launch failure is reported through the splash UI instead of crashing the main process.
- Documented the new smoke check in the testing and acceptance harness.

## Verification

```bash
node --check src/main/js/electron/server_runtime.js
node --check src/main/js/electron/main.js
node --check src/main/js/electron/test/server_runtime.test.js
node src/main/js/electron/test/server_runtime.test.js
node --check src/main/js/electron/test/electron_spawn_error_smoke.test.js
node -e "JSON.parse(require('fs').readFileSync('src/main/js/electron/package.json', 'utf8')); console.log('package json ok')"
npm --prefix src/main/js/electron test
conda run -n dave-dev python -m pytest src/test/python/test/api/test_frontend_contract.py -q
npm --prefix src/main/js/electron run smoke-spawn-error
npm --prefix src/main/js/electron run smoke-app-startup
npm --prefix src/main/js/electron run smoke-port-conflict
DAVE_PYTHON_COMMAND=/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python npm --prefix src/main/js/electron run smoke-python-server
pgrep -af "electron_spawn_error_smoke|electron_python_server_smoke|electron_port_conflict_smoke|electron_app_startup_smoke|server.py .*dave-electron|src/main/js/electron/node_modules/electron/dist/Electron.app"
git diff --check
```

Results:

- Electron main-process, server-runtime, server-runtime test, and spawn-error smoke syntax checks passed.
- `node src/main/js/electron/test/server_runtime.test.js`: passed.
- `package.json` parsed successfully.
- `npm --prefix src/main/js/electron test`: passed.
- `conda run -n dave-dev python -m pytest src/test/python/test/api/test_frontend_contract.py -q`: 39 passed, 2 warnings.
- `npm --prefix src/main/js/electron run smoke-spawn-error`: passed.
- `npm --prefix src/main/js/electron run smoke-app-startup`: passed.
- `npm --prefix src/main/js/electron run smoke-port-conflict`: passed.
- `DAVE_PYTHON_COMMAND=/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python npm --prefix src/main/js/electron run smoke-python-server`: passed.
- Residual-process check returned no matching Electron or DAVE Python server processes.
- `git diff --check`: passed.

## Known Gaps

- This handles child-process spawn failures. Runtime failures after the process starts still use the existing process-close classifier.
- Packaged-app launch failure behavior still needs release-phase validation on target platforms.
