# Phase 4 Acceptance Record: Python Server Args Helper

Date: 2026-06-12

## Scope

- Added `buildPythonServerArgs()` to the Electron server runtime helper.
- Reused the helper from `buildServerLaunchPlan()` so Python startup argv
  construction is directly testable.
- Preserved the existing launch argument order used by `server.py`:
  server path, log directory, script directory, port, and build version.
- Updated the Electron Python server smoke request fixture so `get_plot_data`
  sends the current contracted `styles` shape.

## Validation

Commands run:

```bash
node --check src/main/js/electron/server_runtime.js
node --check src/main/js/electron/test/server_runtime.test.js
node --check src/main/js/electron/test/electron_python_server_smoke.test.js
node src/main/js/electron/test/server_runtime.test.js
npm --prefix src/main/js/electron test
DAVE_PYTHON_COMMAND=/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python npm --prefix src/main/js/electron run smoke-python-server
DAVE_PYTHON_COMMAND=/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python npm --prefix src/main/js/electron run smoke-phase4
```

Results:

- Node syntax checks passed.
- Targeted server runtime tests passed.
- Electron npm test suite passed.
- Electron Python server smoke passed.
- Electron Phase 4 smoke aggregate passed.

## Acceptance

- Electron Python startup argument construction has a focused unit-testable
  helper.
- Existing Python launch plans keep the same command, argument order, and
  default values.
- The real Electron-launched Python server smoke now exercises schema loading,
  plot data, lightcurve data, and shutdown with the current backend request
  contract.
