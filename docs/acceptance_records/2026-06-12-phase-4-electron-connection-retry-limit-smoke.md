# Phase 4 Electron Connection Retry Limit Smoke

Date: 2026-06-12

## Scope

- Added a real Electron smoke test for finite connection retry limits.
- Registered `smoke-connection-retry-limit` in the Electron package scripts.
- Added the smoke check to the Phase 4 aggregate smoke runner.
- Documented the individual smoke command and expected diagnostic behavior in
  the testing acceptance harness.

## Commands

```bash
npm run smoke-connection-retry-limit
node --check test/electron_connection_retry_limit_smoke.test.js && node --check test/electron_phase4_smoke_runner.js && node --check test/electron_phase4_smoke_runner.test.js && node test/electron_phase4_smoke_runner.test.js
npm test
```

## Results

- `smoke-connection-retry-limit` passed against the local Electron runtime.
- Electron Phase 4 smoke runner syntax and unit tests passed.
- The Electron package test suite passed.

## Maintenance Coverage

- The new smoke starts the real Electron app entry point, points it at a closed
  local port, sets short HTTP/retry timing values, and verifies the splash error
  path reports the configured retry limit.
- The existing smoke-runner meta-tests verify that the new smoke script exists
  and has a matching package script.

## Known Gaps

- The aggregate `smoke-phase4` still requires a valid `DAVE_PYTHON_COMMAND` for
  the Python server workflow smoke.
- This slice covers the finite retry error path only; successful startup remains
  covered by `smoke-app-startup` and `smoke-python-server`.
