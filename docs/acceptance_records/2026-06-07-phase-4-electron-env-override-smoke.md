# Phase 4 Electron Environment Override Smoke Slice

## Scope

- Strengthened the Electron app startup smoke test so the temporary config file
  contains an intentionally wrong Python server URL.
- The smoke runner now supplies the real server URL through
  `DAVE_ELECTRON_PYTHON_URL`, proving that environment overrides are honored by
  the real Electron main-process startup path.
- Loosened the Python server smoke workflow trigger so API requests start when
  the Python server reports ready, without waiting for the full GUI page load to
  emit the Electron version log.

## Commands

```bash
node --check src/main/js/electron/test/electron_app_startup_smoke.test.js
npm --prefix src/main/js/electron test
npm --prefix src/main/js/electron run smoke-app-startup
npm --prefix src/main/js/electron run smoke-port-conflict
DAVE_PYTHON_COMMAND=/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python npm --prefix src/main/js/electron run smoke-python-server
pgrep -af "electron_python_server_smoke|electron_port_conflict_smoke|server.py .*dave-electron|src/main/js/electron/node_modules/electron/dist/Electron.app"
git diff --check
```

Result:

- Syntax checks and `npm test` passed.
- `check-electron-runtime`, `smoke-app-startup`, `smoke-port-conflict`, and
  `smoke-python-server` passed when run sequentially.
- The residual-process check returned no matching Electron or DAVE Python server
  processes.
- An earlier `smoke-python-server` run exposed that waiting for the full GUI
  page-load version log can time out after the Python server is already ready;
  this slice now starts API workflow checks on `Server started!`.

## Scientific Coverage

No scientific workflow changed. This slice only affects Electron startup smoke
coverage.

## Known Gaps

- The smoke proves URL override behavior through the real Electron app path.
- Other environment override keys remain covered by unit tests.
- Electron runtime metadata is still covered by `check-electron-runtime`; the
  Python server smoke focuses on server lifecycle and API workflow behavior.
