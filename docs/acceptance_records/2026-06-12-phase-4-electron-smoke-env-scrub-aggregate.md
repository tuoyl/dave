# Phase 4 Acceptance Record: Electron Smoke Aggregate Env Scrub

Date: 2026-06-12
Branch: `revive/refactor-foundation`

## Scope

- Tightened the Electron Phase 4 aggregate smoke runner environment isolation.
- `buildSmokeEnv` now removes inherited `ELECTRON_RUN_AS_NODE` before launching each child smoke script.
- Kept existing Python command isolation: non-Python smoke checks still remove `DAVE_PYTHON_COMMAND` and `PYTHON`, while the Python-server smoke keeps them.
- Added unit coverage proving the source environment is not mutated and child smoke environments do not inherit `ELECTRON_RUN_AS_NODE`.

## Files Changed

- `src/main/js/electron/test/electron_phase4_smoke_runner.js`
- `src/main/js/electron/test/electron_phase4_smoke_runner.test.js`

## Verification

```bash
node --check test/electron_phase4_smoke_runner.js && node --check test/electron_phase4_smoke_runner.test.js
```

Result: passed from `src/main/js/electron`.

```bash
node test/electron_phase4_smoke_runner.test.js
```

Result: `electron_phase4_smoke_runner tests passed`.

```bash
npm --prefix src/main/js/electron test
```

Result: passed.

- Electron runtime check: passed
- Server runtime tests: passed
- HTTP client tests: passed
- Port checker tests: passed
- Electron config tests: passed
- Electron test env tests: passed
- Phase 4 smoke runner tests: passed
- Preload bridge tests: passed
- Electron menu tests: passed
- Electron window options tests: passed
- Node runtime tests: passed

## Notes

- Individual Electron smoke scripts already scrub this variable when spawning Electron. This slice also prevents the aggregate runner from passing it to the child smoke script process itself.
