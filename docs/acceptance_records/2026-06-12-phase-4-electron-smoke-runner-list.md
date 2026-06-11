# Phase 4 Acceptance Record: Electron Smoke Runner List Mode

Date: 2026-06-12

## Scope

- Added list-mode helpers to the Phase 4 Electron smoke runner.
- Added `--list` handling to `test/electron_phase4_smoke.test.js`.
- Added `npm --prefix src/main/js/electron run list-smoke-phase4` as a package script.
- Documented the list command in the L5 GUI smoke test harness section.

## Acceptance Commands

```bash
node --check src/main/js/electron/test/electron_phase4_smoke_runner.js
node --check src/main/js/electron/test/electron_phase4_smoke.test.js
node --check src/main/js/electron/test/electron_phase4_smoke_runner.test.js
node src/main/js/electron/test/electron_phase4_smoke_runner.test.js
npm --prefix src/main/js/electron run list-smoke-phase4
npm --prefix src/main/js/electron test
git diff --check
```

## Results

- Electron smoke runner unit tests passed.
- `list-smoke-phase4` printed the seven current Phase 4 smoke phases.
- `npm --prefix src/main/js/electron test`: passed.

## Notes

- This is a harness-maintenance change only; it does not run the full Electron window smoke suite.
- The list command does not require `DAVE_PYTHON_COMMAND` because it only prints configured smoke phases.
