# Phase 4 Electron Shutdown Decision Helper

Date: 2026-06-11

## Scope

- Added `ServerRuntime.buildStopAction(hasMainWindow, hasServerProcess)` to make Electron shutdown decisions testable.
- Updated `main.js` `stop()` to use the helper while preserving the existing behavior:
  - no main window: ignore;
  - main window without Python child process: quit Electron;
  - main window with Python child process: request server shutdown first.
- Removed the unused `processRunning` state, which was written but never read.

## Verification

```bash
node --check src/main/js/electron/server_runtime.js
node --check src/main/js/electron/main.js
node --check src/main/js/electron/test/server_runtime.test.js
node src/main/js/electron/test/server_runtime.test.js
npm --prefix src/main/js/electron test
conda run -n dave-dev python -m pytest src/test/python/test/api/test_frontend_contract.py -q
npm --prefix src/main/js/electron run smoke-app-startup
npm --prefix src/main/js/electron run smoke-port-conflict
DAVE_PYTHON_COMMAND=/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python npm --prefix src/main/js/electron run smoke-python-server
git diff --check
```

Results:

- `server_runtime`, `main.js`, and `server_runtime.test.js` syntax checks passed.
- `node src/main/js/electron/test/server_runtime.test.js`: passed.
- `npm --prefix src/main/js/electron test`: passed.
- `conda run -n dave-dev python -m pytest src/test/python/test/api/test_frontend_contract.py -q`: 37 passed, 2 warnings.
- `npm --prefix src/main/js/electron run smoke-app-startup`: passed.
- `npm --prefix src/main/js/electron run smoke-port-conflict`: passed.
- `DAVE_PYTHON_COMMAND=/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python npm --prefix src/main/js/electron run smoke-python-server`: passed.
- `git diff --check`: passed.

## Known Gaps

- The helper keeps the current shutdown behavior; it does not redesign the asynchronous shutdown sequence.
- Packaged-app shutdown behavior still needs release-phase validation on target platforms.
