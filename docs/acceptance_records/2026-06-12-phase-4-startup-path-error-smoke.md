# Phase 4 Electron Startup Path Error Smoke

Date: 2026-06-12

## Scope

- Added `smoke-startup-path-error` for the real Electron app entry point.
- The smoke starts Electron with a temporary Python startup configuration whose
  `python.path` points at a missing file.
- The check verifies that the splash UI receives the standard configuration
  error before Electron tries to spawn Python.
- Added the smoke to the Phase 4 aggregate runner and testing harness command
  list.

## Commands

```bash
npm --prefix src/main/js/electron run smoke-startup-path-error
node src/main/js/electron/test/electron_phase4_smoke_runner.test.js
npm --prefix src/main/js/electron test -- --runInBand
git diff --check
```

## Results

- The targeted Electron startup-path smoke passed.
- The Phase 4 smoke runner contract passed.
- The full Electron default test suite passed.
- Whitespace validation passed.

## Maintenance Coverage

- `electron_phase4_smoke_runner.test.js` now asserts that the default Phase 4
  smoke list includes `smoke-startup-path-error`.
- Existing runner contracts verify that the default smoke script exists, has a
  matching `package.json` command, is syntax-checked by `npm test`, and is
  documented in `docs/testing_acceptance_harness.md`.

## Known Gaps

- This smoke covers missing Python startup script paths. Environment startup
  script path errors remain covered by unit-level config validation until the
  environment startup path is exercised by a dedicated smoke.
