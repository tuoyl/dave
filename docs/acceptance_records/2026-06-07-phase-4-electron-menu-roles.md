# Phase 4 Electron Menu Roles Slice

## Context

- Date: 2026-06-07
- Branch: `revive/refactor-foundation`
- Scope: Replace legacy menu selectors with modern Electron menu roles.

## Changes Made

- Added `electron_menu.js` with a testable application menu template builder.
- Updated `main.js` to build the menu through the helper.
- Replaced legacy `selector: "copy:"` and `selector: "paste:"` entries with
  `role: "copy"` and `role: "paste"`.
- Added `test/electron_menu.test.js`.
- Added menu syntax and unit checks to `npm test`.

## Compatibility Impact

Affected workflows:

- Electron application menu.
- Copy and paste menu items.

Behavior changed:

- Copy/paste menu items now use Electron roles, which are portable across
  supported platforms and modern Electron versions.
- About and Quit actions keep the same callbacks.

## Tests And Checks

Commands run:

```bash
node --check src/main/js/electron/electron_menu.js
node --check src/main/js/electron/main.js
npm --prefix src/main/js/electron test
npm --prefix src/main/js/electron run check-electron-runtime
npm --prefix src/main/js/electron run smoke-preload
npm --prefix src/main/js/electron run smoke-app-startup
npm --prefix src/main/js/electron run smoke-port-conflict
DAVE_PYTHON_COMMAND=/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python npm --prefix src/main/js/electron run smoke-python-server
```

Results:

- Syntax checks: passed.
- Electron helper tests: `server_runtime tests passed`; `http_client tests passed`; `port_checker tests passed`; `electron_config tests passed`; `electron_test_env tests passed`; `preload_bridge tests passed`; `electron_menu tests passed`.
- `check-electron-runtime`: passed.
- `smoke-preload`: passed.
- `smoke-app-startup`: passed.
- `smoke-port-conflict`: passed.
- `smoke-python-server`: passed with
  `DAVE_PYTHON_COMMAND=/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python`.

## Residual Risk

- Current smoke tests do not inspect the native menu visually. They validate the
  menu template and keep app startup smoke passing.
