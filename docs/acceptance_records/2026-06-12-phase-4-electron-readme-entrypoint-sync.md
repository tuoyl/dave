# Phase 4 Electron README Entrypoint Sync

Date: 2026-06-12

## Scope

- Added a Phase 4 smoke-runner meta-test for `docs/README.md`.
- The test requires the docs README to keep documenting:
  - the aggregate `smoke-phase4` command with `DAVE_PYTHON_COMMAND`;
  - the Electron `check-node-runtime` upgrade gate.

## Commands

```bash
node --check test/electron_phase4_smoke_runner.test.js
node test/electron_phase4_smoke_runner.test.js
npm test
```

## Results

- Targeted Electron smoke-runner meta-tests passed.
- The Electron package test suite passed.

## Scientific Coverage

- No scientific behavior changed.
- This protects the Phase 4 maintenance entrypoints used before Electron
  dependency and GUI smoke work.

## Known Gaps

- This is a documentation synchronization guard. It does not execute
  `smoke-phase4` or `check-node-runtime`.
