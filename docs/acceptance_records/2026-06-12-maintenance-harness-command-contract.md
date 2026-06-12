# Maintenance Harness Command Contract

## Context

- Date: 2026-06-12
- Branch: `revive/refactor-foundation`
- Scope: Keep the documented continuous maintenance command list aligned with
  the aggregate runner entrypoints future agents should use.

## Changes Made

- Added `test_maintenance_harness_docs.py` to verify that the Continuous
  Maintenance Harness section documents the required Python, science, API, and
  Electron maintenance commands in order.
- Added an AGENTS.md contract check for the phase-specific maintenance
  entrypoints and the Phase 4 smoke timeout override.
- Updated the Phase 2 and Phase 3 aggregate runner compile phases so all
  `src/test/python/test/tools/test_*.py` files are discovered and compiled
  automatically.
- Added runner self-tests that fail if a new tools test file is not included in
  aggregate compile coverage.

## Compatibility Impact

Affected workflows:

- Maintenance harness documentation checks.
- Phase 2 science regression aggregate compile coverage.
- Phase 3 API contract aggregate compile coverage.

Behavior changed:

- Runtime behavior is unchanged.
- Future tools test modules are now compiled by both aggregate maintenance
  runners without hand-editing the compile path list.

## Tests And Checks

Commands run:

```bash
conda run -n dave-dev python -m pytest src/test/python/test/tools -q
conda run -n dave-dev python tools/run_api_contract_checks.py
conda run -n dave-dev python tools/run_science_regression_checks.py
```

Results:

- Tools meta-tests passed: 37 passed.
- Full API contract runner passed, including:
  - 14 API runner tests;
  - 105 contract assertion tests;
  - 761 endpoint contract tests;
  - 59 frontend contract tests;
  - 49 API route contract tests.
- Full science regression runner passed, including:
  - 21 science runner tests;
  - 23 model regression tests;
  - 124 utils regression tests.

## Known Gaps

- This is a maintenance harness contract change. It does not run the full
  Electron `smoke-phase4` command or packaged-release checks.
