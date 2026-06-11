# Phase 4 Electron Config Error Smoke

Date: 2026-06-11

## Scope

- Added an Electron error configuration object that preserves the default splash page path when configuration loading fails.
- Updated the Electron main process to stop at the splash error path when `mainConfig.error` is present instead of trying to launch the Python server.
- Added `smoke-config-error`, a real Electron smoke test that starts the app with a missing config file and requires the splash error path to report the failure.
- Documented the new smoke check in the testing and acceptance harness.

## Verification

```bash
node --check src/main/js/electron/electron_config.js
node --check src/main/js/electron/main.js
node --check src/main/js/electron/test/electron_config.test.js
node --check src/main/js/electron/test/electron_config_error_smoke.test.js
node -e "JSON.parse(require('fs').readFileSync('src/main/js/electron/package.json', 'utf8')); console.log('package json ok')"
node src/main/js/electron/test/electron_config.test.js
npm --prefix src/main/js/electron test
conda run -n dave-dev python -m pytest src/test/python/test/api/test_frontend_contract.py -q
npm --prefix src/main/js/electron run smoke-config-error
npm --prefix src/main/js/electron run smoke-app-startup
npm --prefix src/main/js/electron run smoke-port-conflict
DAVE_PYTHON_COMMAND=/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python npm --prefix src/main/js/electron run smoke-python-server
pgrep -af "electron_config_error_smoke|electron_python_server_smoke|electron_port_conflict_smoke|electron_app_startup_smoke|server.py .*dave-electron|src/main/js/electron/node_modules/electron/dist/Electron.app"
git diff --check
```

Results:

- Electron config, main-process, and smoke-test syntax checks passed.
- `package.json` parsed successfully.
- `node src/main/js/electron/test/electron_config.test.js`: passed.
- `npm --prefix src/main/js/electron test`: passed.
- `conda run -n dave-dev python -m pytest src/test/python/test/api/test_frontend_contract.py -q`: 37 passed, 2 warnings.
- `npm --prefix src/main/js/electron run smoke-config-error`: passed.
- `npm --prefix src/main/js/electron run smoke-app-startup`: passed.
- `npm --prefix src/main/js/electron run smoke-port-conflict`: passed.
- `DAVE_PYTHON_COMMAND=/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python npm --prefix src/main/js/electron run smoke-python-server`: passed.
- Residual-process check returned no matching Electron or DAVE Python server processes.
- `git diff --check`: passed.

## Known Gaps

- This verifies the error reporting path, not the visual rendering of the splash page.
- Packaged-app configuration error behavior still needs release-phase validation on target platforms.
