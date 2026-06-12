# Phase 4 Acceptance Record: Electron Smoke Runner Timeout

## Scope

- Added a default per-check timeout to the Phase 4 Electron smoke aggregate
  runner.
- `DAVE_PHASE4_SMOKE_TIMEOUT_MS` can override the default timeout when running
  `smoke-phase4`.
- Timed-out child smoke checks now report `<check> timed out after <ms> ms`
  instead of depending on raw `spawnSync` error formatting.
- Added unit coverage for timeout parsing, default timeout propagation,
  environment override behavior, and timeout diagnostics.

## Commands

```bash
node --check test/electron_phase4_smoke_runner.js && node --check test/electron_phase4_smoke_runner.test.js
node test/electron_phase4_smoke_runner.test.js
npm test
```

Result:

- Electron smoke runner syntax checks passed.
- Electron smoke runner tests passed.
- Electron package unit/syntax test suite passed.

## Maintenance Coverage

- This is a Phase 4 smoke-harness hardening slice.
- It prevents `smoke-phase4` from hanging indefinitely when a child smoke
  process stalls.
- It does not change Electron startup behavior, Python server lifecycle
  behavior, renderer preload behavior, or scientific workflows.

## Known Gaps

- The default timeout is a runner constant, not a documented CI policy.
- Full Electron `smoke-phase4` still requires a working Electron runtime and a
  DAVE development Python command for the Python-server smoke.
