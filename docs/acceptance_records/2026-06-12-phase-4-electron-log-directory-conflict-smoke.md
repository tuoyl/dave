# Phase 4 Electron Log Directory Conflict Smoke

Date: 2026-06-12

## Scope

- Added a real Electron smoke test for log directory conflict handling.
- Registered `smoke-log-directory-conflict` in the Electron package scripts.
- Added the smoke check to the Phase 4 aggregate smoke runner.
- Documented the individual smoke command and diagnostic behavior in the
  testing acceptance harness.

## Commands

```bash
npm run smoke-log-directory-conflict
node --check test/electron_log_directory_conflict_smoke.test.js && node --check test/electron_phase4_smoke_runner.js && node --check test/electron_phase4_smoke_runner.test.js && node test/electron_phase4_smoke_runner.test.js
npm test
```

## Results

- `smoke-log-directory-conflict` passed against the local Electron runtime.
- Electron Phase 4 smoke runner syntax and unit tests passed.
- The Electron package test suite passed.

## Maintenance Coverage

- The new smoke starts the real Electron app entry point with a Python startup
  config whose log directory path already exists as a file.
- The smoke verifies that Electron reports `Error creating log directory|`
  through the splash error path before trying to spawn Python.
- The existing smoke-runner meta-tests verify that the new smoke script exists
  and has a matching package script.

## Known Gaps

- This smoke covers the log directory conflict error path only.
- Successful log file writes remain covered indirectly by the Python server
  workflow smoke and should be revisited during release packaging checks.
