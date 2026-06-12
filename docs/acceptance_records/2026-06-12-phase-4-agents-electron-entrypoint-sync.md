# Phase 4 AGENTS Electron Entrypoint Sync

Date: 2026-06-12

## Scope

- Documented the Electron `check-node-runtime` upgrade gate in `AGENTS.md`.
- Added a Phase 4 smoke-runner meta-test requiring `AGENTS.md` to document:
  - the aggregate `smoke-phase4` command with `DAVE_PYTHON_COMMAND`;
  - the Electron runtime upgrade gate.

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
- This protects the agent entrypoint for Phase 4 Electron startup and runtime
  upgrade work.

## Known Gaps

- This is a documentation synchronization guard. It does not run the GUI smoke
  workflow or the runtime upgrade gate.
