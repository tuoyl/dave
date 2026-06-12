# Phase 4 Electron HTTP Timeout Config

Date: 2026-06-12

## Scope

- Added a normalized Electron HTTP timeout config value.
- Kept the default aligned with `http_client.DEFAULT_TIMEOUT_MS`.
- Added `DAVE_ELECTRON_HTTP_TIMEOUT_MS` as an environment override.
- Wired Electron server connection probes and shutdown requests to use the
  normalized timeout.

## Commands

```bash
node --check main.js && node --check electron_config.js && node --check test/electron_config.test.js && node test/electron_config.test.js
npm test
```

## Results

- Targeted Electron main/config syntax checks passed.
- Targeted Electron config unit tests passed.
- The Electron package test suite passed.

## Maintenance Coverage

- `electron_config.test.js` now covers default HTTP timeout normalization.
- The tests cover explicit config values, environment overrides, and invalid
  environment override behavior.

## Known Gaps

- This slice configures the timeout used by Electron HTTP probes.
- It does not change the Phase 4 aggregate smoke runner timeout; that remains
  controlled by `DAVE_PHASE4_SMOKE_TIMEOUT_MS`.
