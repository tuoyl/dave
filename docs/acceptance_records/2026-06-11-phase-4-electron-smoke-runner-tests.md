# Phase 4 Electron Smoke Runner Tests

Date: 2026-06-11

## Scope

- Extracted the `smoke-phase4` orchestration logic into `test/electron_phase4_smoke_runner.js`.
- Kept `test/electron_phase4_smoke.test.js` as a thin command-line wrapper.
- Added `test/electron_phase4_smoke_runner.test.js` to cover Python-command detection, per-check environment isolation, the no-Python fast-fail path, and successful sequential execution with a fake runner.
- Updated `npm --prefix src/main/js/electron test` so the runner module and its unit test are checked by the default Electron test entry point.

## Verification

- `node --check src/main/js/electron/test/electron_phase4_smoke_runner.js`
- `node --check src/main/js/electron/test/electron_phase4_smoke_runner.test.js`
- `node src/main/js/electron/test/electron_phase4_smoke_runner.test.js`
- `npm --prefix src/main/js/electron test`
- `conda run -n dave-dev python -m pytest src/test/python/test/api/test_frontend_contract.py -q`
- `DAVE_PYTHON_COMMAND=/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python npm --prefix src/main/js/electron run smoke-phase4`
- `env -u DAVE_PYTHON_COMMAND -u PYTHON node src/main/js/electron/test/electron_phase4_smoke.test.js`
- `pgrep -af "electron_phase4_smoke|electron_spawn_error_smoke|electron_python_server_smoke|electron_port_conflict_smoke|electron_app_startup_smoke|electron_config_error_smoke|electron_preload_smoke|server.py .*dave-electron|src/main/js/electron/node_modules/electron/dist/Electron.app"`
- `git diff --check`

## Results

- Electron package tests passed.
- Python frontend contract tests passed: `39 passed, 2 warnings`.
- `smoke-phase4` passed all included checks.
- The no-Python-command check failed fast with the expected diagnostic.
- No persistent Electron or DAVE Python server smoke processes remained after the smoke run.
- Whitespace check passed.

## Known Gaps

- These tests validate the local smoke runner orchestration. They do not replace CI job configuration or packaged app release checks.
