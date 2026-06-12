# Phase 2 Acceptance Record: Joined/Divided Lightcurves Engine Regression

Date: 2026-06-12

## Scope

Joined/divided lightcurve workflows already had API-route contract coverage and
broad engine smoke coverage. This slice adds direct engine-level numeric
coverage for `DaveEngine.get_divided_lightcurves_from_colors` and
`DaveEngine.get_joined_lightcurves`.

## Change

- Added `test_get_divided_lightcurves_from_colors_returns_source_and_ratio_grids`
  in `src/test/python/test/utils/test_dave_engine.py`.
- Added `test_get_joined_lightcurves_returns_matching_rate_series` in
  `src/test/python/test/utils/test_dave_engine.py`.
- The divided-lightcurve test calls `DaveEngine.get_divided_lightcurves_from_colors`
  directly against the existing `test.evt` fixture using the GUI/API color-ratio
  filters.
- The joined-lightcurve test calls `DaveEngine.get_joined_lightcurves` directly
  against the existing `Test_Input_2.lc` fixture for both lightcurve inputs.
- The tests verify:
  - the result shapes expected by the GUI/API contracts;
  - source count-rate values and errors;
  - color-ratio values and propagated errors;
  - lightcurve time and GTI payloads;
  - joined lightcurve values and errors from both inputs.
- Updated `SCIENCE_WORKFLOW_COVERAGE` so Joined/divided light curves now
  documents engine numeric checks instead of only smoke coverage.

## Acceptance Criteria

- Joined/divided lightcurve workflows have direct engine-level numeric coverage.
- The workflow coverage inventory reflects the deeper Joined/divided lightcurve
  coverage.
- The full Phase 2/L4 science regression runner passes.

## Validation

```bash
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py::test_get_divided_lightcurves_from_colors_returns_source_and_ratio_grids src/test/python/test/utils/test_dave_engine.py::test_get_joined_lightcurves_returns_matching_rate_series -q
# 2 passed, 4 warnings

conda run -n dave-dev python -m pytest src/test/python/test/tools/test_run_science_regression_checks.py -q
# 18 passed

conda run -n dave-dev python tools/run_science_regression_checks.py --list-workflows
# Joined/divided light curves lists engine joined-rate and color-ratio numeric checks

conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py -q
# 20 passed, 28 warnings

conda run -n dave-dev python tools/run_science_regression_checks.py
# science-runner-tests: 18 passed
# model-regressions: 23 passed, 2 warnings
# utils-regressions: 65 passed, 30 warnings
```

Warnings were the existing optional `numba`, HENDRICS NetCDF fallback, Stingray
time sorting, HENDRICS FITS lightcurve, low-segment RMS, Bootstrap simulation,
cross-spectrum low-`n_ave`/sqrt, and phase-lag low-`n_ave` warnings.

## Known Gaps

- The direct engine regressions cover the current color-ratio and identical
  lightcurve fixture paths. Four-color ratio joins, user filters, and
  background subtraction are now covered separately. Unequal-duration sentinels
  are covered by
  `2026-06-12-phase-2-joined-divided-unequal-duration-regression.md`.
