# Phase 2 Acceptance Record: Bootstrap Engine Output Regression

Date: 2026-06-12

## Scope

The scientific workflow inventory identified Bootstrap as mostly protected by
API-route contract coverage. This slice adds direct engine-level regression
coverage for `DaveEngine.get_bootstrap_results`.

## Change

- Added `test_get_bootstrap_results_returns_finite_parameter_and_power_errors`
  in `src/test/python/test/utils/test_dave_engine.py`.
- The test runs the Bootstrap engine workflow against the existing `test.evt`
  fixture with a constant model, fixed seed parameter, one iteration, and the
  same averaged fractional PDS setup used by the API route test.
- The test verifies:
  - the result has the expected three sections;
  - the fitted parameter entry is named `amplitude`;
  - the bootstrap parameter error is finite and non-negative;
  - the returned power mean/error arrays have matching three-bin shape;
  - the representative power means remain zero for the current one-iteration
    fixture path;
  - all power errors are finite and non-negative.
- Updated `SCIENCE_WORKFLOW_COVERAGE` so Bootstrap now references the engine
  regression test in addition to API route coverage.

## Acceptance Criteria

- Bootstrap has direct engine-level output-shape and finite-value coverage.
- The workflow coverage inventory reflects the deeper Bootstrap coverage.
- The full Phase 2/L4 science regression runner passes.

## Validation

```bash
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py::test_get_bootstrap_results_returns_finite_parameter_and_power_errors -q
# 1 passed, 6 warnings

conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py -q
# 7 passed, 10 warnings

conda run -n dave-dev python -m pytest src/test/python/test/tools/test_run_science_regression_checks.py -q
# 18 passed

conda run -n dave-dev python tools/run_science_regression_checks.py --list-workflows
# Bootstrap now lists src/test/python/test/utils/test_dave_engine.py and src/test/python/test/api/test_server.py

conda run -n dave-dev python tools/run_science_regression_checks.py
# science-runner-tests: 18 passed
# model-regressions: 23 passed, 2 warnings
# utils-regressions: 52 passed, 12 warnings
```

Warnings were the existing optional `numba`, HENDRICS NetCDF fallback, Stingray
time sorting, HENDRICS FITS lightcurve, and Bootstrap-specific Stingray
low-segment/Poisson simulation warnings.

## Known Gaps

- The simulator adapter now honors integer seeds deterministically in
  `2026-06-12-phase-2-simulator-seed-determinism.md`. The full Bootstrap path is
  still not a deterministic golden numeric regression across repeated calls
  because the downstream fitting path can still vary. This slice intentionally
  records stable structural and finite-value invariants only. A later Bootstrap
  algorithm slice should decide whether and how to make the fitting path
  reproducible enough for confidence-value golden tests.
