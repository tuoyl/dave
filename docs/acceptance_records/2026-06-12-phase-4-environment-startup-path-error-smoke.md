# Phase 4 Electron Environment Startup Path Error Smoke

Date: 2026-06-12

## Scope

- Added `smoke-environment-startup-path-error` for the real Electron app entry
  point.
- The smoke starts Electron with a temporary environment startup configuration
  whose `environment.path` points at a missing file while Python startup mode is
  disabled.
- The check verifies that the splash UI receives the standard configuration
  error before Electron tries to spawn the environment launcher.
- Added the smoke to the Phase 4 aggregate runner and testing harness command
  list.

## Commands

```bash
npm --prefix src/main/js/electron run smoke-environment-startup-path-error
node src/main/js/electron/test/electron_phase4_smoke_runner.test.js
npm --prefix src/main/js/electron test -- --runInBand
git diff --check
```

## Results

- The targeted Electron environment startup-path smoke passed.
- The Phase 4 smoke runner contract passed.
- The full Electron default test suite passed.
- Whitespace validation passed.

## Maintenance Coverage

- `electron_phase4_smoke_runner.test.js` now asserts that the default Phase 4
  smoke list includes `smoke-environment-startup-path-error`.
- Existing runner contracts verify that the default smoke script exists, has a
  matching `package.json` command, is syntax-checked by `npm test`, and is
  documented in `docs/testing_acceptance_harness.md`.
- Together with `smoke-startup-path-error`, Electron now has real-app smoke
  coverage for both startup path branches guarded by config validation.

## Known Gaps

- The check covers missing environment launcher files. Interpreter availability,
  shell behavior, permissions, and child-process spawn diagnostics remain
  covered by the existing Phase 4 smoke tests.
