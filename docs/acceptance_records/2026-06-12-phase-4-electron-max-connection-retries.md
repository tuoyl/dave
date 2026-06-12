# Phase 4 Electron Max Connection Retries

Date: 2026-06-12

## Scope

- Added optional max connection retry configuration for Electron startup.
- Kept the default behavior as unlimited connection retries.
- Added `DAVE_ELECTRON_MAX_CONNECTION_RETRIES` as an environment override.
- Added server runtime classification for whether a failed connection probe
  should retry or report a startup error.
- Wired Electron startup to show an explicit error when the configured retry
  limit is reached.

## Commands

```bash
node --check main.js && node --check electron_config.js && node --check server_runtime.js && node --check test/electron_config.test.js && node --check test/server_runtime.test.js && node test/electron_config.test.js && node test/server_runtime.test.js
npm test
```

## Results

- Targeted Electron main/config/runtime syntax checks passed.
- Targeted Electron config and server runtime unit tests passed.
- The Electron package test suite passed.

## Maintenance Coverage

- `electron_config.test.js` now covers default, explicit config, environment
  override, and invalid override behavior for max connection retries.
- `server_runtime.test.js` now covers unlimited retry behavior, retry-before-
  limit behavior, and failure-at-limit behavior.

## Known Gaps

- This slice does not add a dedicated smoke test for the finite-retry error
  path.
- The default remains unlimited retries to preserve current interactive desktop
  behavior.
