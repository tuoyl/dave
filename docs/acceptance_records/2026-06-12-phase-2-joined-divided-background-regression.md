# Phase 2 Acceptance Record: Joined/Divided Background Regression

Date: 2026-06-12

## Scope

This slice expands direct Joined/divided lightcurve coverage for background
subtraction in color-ratio workflows.

## Change

- Added
  `test_get_divided_lightcurves_from_colors_applies_background_subtraction` in
  `src/test/python/test/utils/test_dave_engine.py`.
- The test calls `DaveEngine.get_divided_lightcurves_from_colors` against
  `test.evt` with a generated decimated event background fixture.
- The test verifies:
  - the five-section result shape expected by the GUI/API contract;
  - background-subtracted source count-rate values and propagated errors;
  - background-subtracted color-ratio values and current propagated-error
    behavior;
  - the shared 64-bin time series and GTI payload.

## Acceptance Criteria

- Background input is exercised through the direct divided-lightcurve engine
  path.
- The background-subtracted source count-rate and color-ratio outputs have
  stable representative values.
- Existing unfiltered, four-color, and user-filter regressions remain valid.

## Validation

```bash
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py::test_get_divided_lightcurves_from_colors_applies_background_subtraction -q
# 1 passed, 3 warnings

conda run -n dave-dev python -m py_compile src/test/python/test/utils/test_dave_engine.py
# passed

conda run -n dave-dev python tools/run_science_regression_checks.py
# science regression checks passed
# utils-regressions: 111 passed, 103 warnings
```

Warnings were the existing optional `numba`, HENDRICS NetCDF fallback, Stingray
time sorting, HENDRICS FITS lightcurve, low-segment RMS, Bootstrap simulation,
cross-spectrum low-`n_ave`/sqrt, lightcurve variance, and phase-lag
low-`n_ave` warnings.

## Known Gaps

- Unequal lightcurve durations are covered by
  `2026-06-12-phase-2-joined-divided-unequal-duration-regression.md`.
