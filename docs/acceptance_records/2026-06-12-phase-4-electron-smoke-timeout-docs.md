# Phase 4 Electron Smoke Timeout Documentation

Date: 2026-06-12

## Scope

- Documented the per-check `smoke-phase4` timeout policy in the testing
  acceptance harness.
- Documented `DAVE_PHASE4_SMOKE_TIMEOUT_MS` in `AGENTS.md` so maintenance
  agents can tune slow CI or diagnose a hung Electron smoke process.
- Added an Electron smoke runner meta-test that checks the documented timeout
  override and default timeout stay visible in both maintenance documents.

## Commands

```bash
node --check test/electron_phase4_smoke_runner.test.js && node test/electron_phase4_smoke_runner.test.js
npm test
```

## Results

- `electron_phase4_smoke_runner` syntax and unit tests passed.
- The Electron package test suite passed.

## Maintenance Coverage

- The default timeout remains owned by
  `test/electron_phase4_smoke_runner.js`.
- The new documentation meta-test catches future drift if the timeout override
  is removed from either the testing harness or `AGENTS.md`.

## Known Gaps

- This slice verifies the smoke runner documentation contract only.
- A real `smoke-phase4` run still requires an Electron runtime and a valid
  `DAVE_PYTHON_COMMAND`.
