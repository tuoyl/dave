# Phase 4 Acceptance Record: Python Launch Config Fields

Date: 2026-06-12

## Scope

- Added Electron config support for `python.scriptDir`.
- Added Electron config support for top-level `buildVersion`.
- Added environment overrides:
  - `DAVE_ELECTRON_PYTHON_SCRIPT_DIR`
  - `DAVE_ELECTRON_BUILD_VERSION`
- Updated Electron startup so Python launch plans receive configured script
  directory and build version values instead of main-process hardcoded values.
- Preserved existing defaults through `server_runtime` when the new config
  fields are absent.

## Validation

Commands run:

```bash
node --check src/main/js/electron/electron_config.js
node --check src/main/js/electron/main.js
node --check src/main/js/electron/test/electron_config.test.js
node src/main/js/electron/test/electron_config.test.js
npm --prefix src/main/js/electron test
DAVE_PYTHON_COMMAND=/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python npm --prefix src/main/js/electron run smoke-phase4
```

Results:

- Node syntax checks passed.
- Targeted Electron config tests passed.
- Electron npm test suite passed.
- Electron Phase 4 smoke aggregate passed.

## Acceptance

- Future Electron packaging and smoke environments can override the Python
  server script directory and build version without editing `main.js`.
- Legacy configs that omit these fields continue to use the existing
  `server_runtime` defaults.
