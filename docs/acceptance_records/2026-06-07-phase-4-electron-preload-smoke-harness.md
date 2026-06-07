# Phase 4 Electron Preload Smoke Harness Slice

## Context

- Date: 2026-06-07
- Branch: `revive/refactor-foundation`
- Scope: Add a real Electron preload smoke harness.

## Changes Made

- Added `test/preload_smoke_main.js`, a hidden-window Electron entry point that
  verifies:
  - renderer `require` is unavailable;
  - `window.daveElectron.send` is exposed by preload;
  - `window.daveElectron.copyToClipboard` is exposed by preload.
- Added `test/electron_preload_smoke.test.js`, a Node runner that launches the
  local Electron binary and fails on timeout or smoke failure.
- Added `npm run smoke-preload`.
- Updated the testing harness to document the smoke command and its expected
  environment requirements.

## Compatibility Impact

Affected workflows:

- Electron test and smoke-test workflow only.

Behavior changed:

- No application runtime behavior changed.
- The new smoke command is intentionally separate from default `npm test`
  because it requires a working local Electron binary and a GUI-capable runtime.

## Tests And Checks

Commands run:

```bash
node --check src/main/js/electron/test/preload_smoke_main.js
node --check src/main/js/electron/test/electron_preload_smoke.test.js
npm --prefix src/main/js/electron test
python -m json.tool src/main/js/electron/package.json
npm --prefix src/main/js/electron run smoke-preload
```

Results:

- Smoke harness syntax checks: passed.
- Electron helper tests: `server_runtime tests passed`; `http_client tests passed`; `port_checker tests passed`; `electron_config tests passed`.
- `package.json` parsed successfully.
- `smoke-preload`: failed with exit code 3 and this diagnostic:
  `Expected to run under Electron with main-process APIs, but got node v8.2.1 and electron export type string`.

## Residual Risk

- The smoke harness is in place, but the current local Electron installation is
  not a usable Electron runtime for the smoke test. The next Phase 4 dependency
  slice should make Electron installation reproducible and align
  `package.json`, `node_modules`, and the supported Node version before making
  this smoke command a required passing gate.
