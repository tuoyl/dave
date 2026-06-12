# Phase 2 Acceptance Record: Lightcurve Engine Regression

Date: 2026-06-12

## Scope

Light curve generation already had adapter coverage and a broad engine smoke
test. This slice adds direct engine-level numeric coverage for
`DaveEngine.get_lightcurve`.

## Change

- Added `test_get_lightcurve_returns_time_rate_and_baseline_grid` in
  `src/test/python/test/utils/test_dave_engine.py`.
- The test calls `DaveEngine.get_lightcurve` directly against the existing
  `test.evt` fixture using the GUI/API lightcurve parameters.
- The test verifies:
  - the 23-section result shape expected by the GUI/API contract;
  - the 64-bin time, count-rate, and error arrays;
  - GTI start/stop payload values;
  - representative baseline and mean-flux arrays;
  - the currently empty long-term-variability and warning payloads.
- Updated `SCIENCE_WORKFLOW_COVERAGE` so Light curve generation now documents
  engine numeric checks instead of only smoke coverage.

## Acceptance Criteria

- Light curve generation has direct engine-level numeric coverage.
- The workflow coverage inventory reflects the deeper Light curve coverage.
- The full Phase 2/L4 science regression runner passes.

## Validation

```bash
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py::test_get_lightcurve_returns_time_rate_and_baseline_grid -q
# 1 passed, 3 warnings

conda run -n dave-dev python -m pytest src/test/python/test/tools/test_run_science_regression_checks.py -q
# 18 passed

conda run -n dave-dev python tools/run_science_regression_checks.py --list-workflows
# Light curve generation lists engine time/rate/baseline numeric checks

conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py -q
# 16 passed, 22 warnings

conda run -n dave-dev python tools/run_science_regression_checks.py
# science-runner-tests: 18 passed
# model-regressions: 23 passed, 2 warnings
# utils-regressions: 61 passed, 25 warnings
```

Warnings were the existing optional `numba`, HENDRICS NetCDF fallback, Stingray
time sorting, HENDRICS FITS lightcurve, low-segment RMS, Bootstrap simulation,
RMS-vs-countrate covariance, and phase-lag low-`n_ave` warnings.

## Known Gaps

- The direct engine regression covers the current unfiltered event fixture path
  with baseline and mean-flux enabled. Filtered event input is now covered
  separately. External GTI input is now covered separately. Explicit variance
  options are now covered separately. Background subtraction is now covered
  separately. Future slices should add engine coverage for FITS lightcurve
  inputs.
