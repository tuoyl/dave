# Phase 4 Electron Smoke Aggregate

Date: 2026-06-11

## Scope

- Added `npm --prefix src/main/js/electron run smoke-phase4` as the aggregate Electron Phase 4 smoke entry point.
- Added `test/electron_phase4_smoke.test.js` to run the Electron runtime check, preload smoke, app startup smoke, config-error smoke, port-conflict smoke, spawn-error smoke, and Python-server smoke in sequence.
- Isolated `DAVE_PYTHON_COMMAND` and `PYTHON` from all smoke checks except `smoke-python-server`, so the Python command required for the real-server smoke does not break the spawn-error smoke.
- Updated `docs/testing_acceptance_harness.md` to document `smoke-phase4` as the recommended Phase 4 smoke command and keep individual smoke commands for targeted diagnosis.

## Verification

- `node --check src/main/js/electron/test/electron_phase4_smoke.test.js`
- `node -e "JSON.parse(require('fs').readFileSync('src/main/js/electron/package.json', 'utf8')); console.log('package.json parsed')"`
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
- The negative no-Python-command check failed fast with the expected diagnostic.
- No Electron or DAVE Python server smoke processes remained after the smoke run.
- Whitespace check passed.

## Known Gaps

- `smoke-phase4` is still a local smoke harness, not a packaged-release check. Release validation still needs platform-specific package build and launch checks.
