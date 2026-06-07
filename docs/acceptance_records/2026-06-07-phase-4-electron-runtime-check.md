# Phase 4 Electron Runtime Check Slice

## Context

- Date: 2026-06-07
- Branch: `revive/refactor-foundation`
- Scope: Add a fast Electron runtime diagnostic before GUI smoke tests.

## Changes Made

- Added `test/electron_runtime_probe.js`, an Electron main-process probe that
  reports Node, Electron, Chrome, and exported API availability.
- Added `test/electron_runtime_check.test.js`, a Node runner that launches the
  local Electron binary with the probe and fails on timeout or missing
  main-process APIs.
- Added `npm run check-electron-runtime`.
- Added syntax checks for the new runtime probe and runner to default
  `npm test`.
- Updated the testing harness to document the runtime gate before preload smoke
  tests.

## Compatibility Impact

Affected workflows:

- Electron environment validation and GUI smoke-test readiness.

Behavior changed:

- No application runtime behavior changed.
- The new runtime check is intentionally separate from default `npm test`
  execution because it requires a working Electron binary.

## Tests And Checks

Commands run:

```bash
node --check src/main/js/electron/test/electron_runtime_probe.js
node --check src/main/js/electron/test/electron_runtime_check.test.js
npm --prefix src/main/js/electron test
python -m json.tool src/main/js/electron/package.json
npm --prefix src/main/js/electron run check-electron-runtime
```

Results:

- Syntax checks: passed.
- Electron helper tests: `server_runtime tests passed`; `http_client tests passed`; `port_checker tests passed`; `electron_config tests passed`.
- `package.json` parsed successfully.
- `check-electron-runtime`: failed with exit code 3 and this diagnostic:
  `Expected an Electron main-process runtime, but got node v8.2.1 and electron export type string`.
  The JSON diagnostic reported `electronVersion: null`, `hasApp: false`,
  `hasBrowserWindow: false`, and `hasIpcMain: false`.

## Residual Risk

- The current local Electron install is expected to fail this runtime check
  until the dependency installation is made reproducible and aligned with a
  supported Node/Electron pair.
