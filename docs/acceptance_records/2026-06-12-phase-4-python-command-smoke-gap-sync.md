# Phase 4 Acceptance Record: Python Command Smoke Gap Sync

Date: 2026-06-12

## Scope

This slice synchronizes an older Python command configuration acceptance record
with the current Phase 4 Electron smoke coverage.

## Change

- Updated `2026-06-07-phase-4-python-command-config.md` so it no longer lists
  real Python server smoke launch as an open residual risk.
- The resolved coverage points to
  `2026-06-07-phase-4-electron-python-server-smoke.md`.
- Existing Electron smoke-runner tests already verify that:
  - `smoke-python-server` is part of `DEFAULT_CHECKS`;
  - default smoke check scripts exist;
  - default smoke checks match `package.json` scripts;
  - non-Python smoke subsets scrub `DAVE_PYTHON_COMMAND`;
  - Python smoke checks retain the configured Python command.

## Acceptance Criteria

- The old Python command config record points to current Python server smoke
  coverage.
- Phase 4 smoke runner tests pass.

## Validation

```bash
node src/main/js/electron/test/electron_phase4_smoke_runner.test.js
# electron_phase4_smoke_runner tests passed

npm --prefix src/main/js/electron test -- --runInBand
# electron test runner passed
```

## Known Gaps

- Browser-level file-selection and plot-interaction smoke coverage remains a
  future Phase 4/5 GUI workflow slice.
