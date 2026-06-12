# Phase 4 Electron Preload Bridge Slice

## Context

- Date: 2026-06-07
- Branch: `revive/refactor-foundation`
- Scope: Move renderer Electron API access behind a preload bridge.

## Changes Made

- Added `preload.js` exposing a narrow `window.daveElectron` bridge for:
  - IPC event sends;
  - clipboard writes.
- Configured `BrowserWindow` with:
  - `nodeIntegration: false`;
  - the new preload script.
- Replaced direct renderer `require('electron')` usage in:
  - `splash_page.html`;
  - `master_page.js`;
  - `common.js`.
- Added a browser `navigator.clipboard` fallback for clipboard copy when the
  Electron bridge is unavailable.
- Updated frontend contract tests to require no direct first-party renderer
  Electron imports and to assert preload configuration.
- Added preload syntax checking to `npm test`.
- Updated the testing harness to reflect the new renderer bridge checks.

## Compatibility Impact

Affected workflows:

- Splash-to-main IPC startup event.
- Main page IPC events for logging and server relaunch.
- Copy-to-clipboard behavior in model selector workflows.

Behavior changed:

- Renderer pages no longer import Electron modules directly.
- Electron-only IPC and clipboard operations now go through
  `window.daveElectron`.
- Browser fallback clipboard behavior is available when supported.

## Tests And Checks

Commands run:

```bash
node --check src/main/js/electron/preload.js
node --check src/main/js/electron/main.js
npm --prefix src/main/js/electron test
conda run -n dave-dev python -m pytest src/test/python/test/api/test_frontend_contract.py -q
rg -n "require\\(['\\\"]electron['\\\"]\\)|\\bipcRenderer\\b|\\belectron\\." src/main/resources/templates src/main/resources/static/scripts -g '!static/scripts/external/**'
python -m py_compile src/test/python/test/api/test_frontend_contract.py
python -m json.tool src/main/js/electron/package.json
conda run -n dave-dev python -m pytest src/test/python/test/api -q
```

Results:

- Node syntax checks: passed.
- Electron runtime tests: `server_runtime tests passed`; `http_client tests passed`; `port_checker tests passed`; `electron_config tests passed`.
- Frontend contract tests: 7 passed, 2 warnings in 18.31s.
- Direct first-party renderer Electron API scan: no matches.
- `package.json` parsed successfully.
- API tests: 87 passed, 12 warnings in 46.38s.

## Residual Risk

- A real Electron preload smoke harness now exists; see
  `2026-06-07-phase-4-electron-preload-smoke-harness.md`.
- The smoke command still depends on a usable local Electron runtime. Full GUI
  workflow coverage for file selection and plot interaction remains separate
  Phase 4 work.
- Context isolation is not enabled in this slice because Electron 1.7 predates
  modern defaults; full renderer isolation should be handled with the future
  Electron upgrade.
