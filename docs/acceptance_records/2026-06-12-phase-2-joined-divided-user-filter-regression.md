# Phase 2 Acceptance Record: Joined/Divided User Filter Regression

Date: 2026-06-12

## Scope

This slice expands direct Joined/divided lightcurve coverage for user filters
combined with color-ratio filters.

## Change

- Added `test_get_divided_lightcurves_from_colors_applies_user_filters` in
  `src/test/python/test/utils/test_dave_engine.py`.
- The test calls `DaveEngine.get_divided_lightcurves_from_colors` against
  `test.evt` with:
  - a user `TIME` filter `[128, 512]`;
  - `Color_B`: `[257, 512]`;
  - `Color_A`: `[1, 256]`.
- The test verifies:
  - the five-section result shape expected by the GUI/API contract;
  - filtered total count-rate and color-ratio series with propagated errors;
  - the filtered 24-bin time series;
  - GTI start/stop payload values `[128]` and `[512]`.

## Acceptance Criteria

- User filters are applied together with color filters in the direct engine
  path.
- The filtered output has stable representative values and propagated errors.
- The existing unfiltered two-color and four-color regressions remain valid.

## Validation

```bash
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py::test_get_divided_lightcurves_from_colors_applies_user_filters -q
# 1 passed, 3 warnings

conda run -n dave-dev python -m py_compile src/test/python/test/utils/test_dave_engine.py
# passed

conda run -n dave-dev python tools/run_science_regression_checks.py
# science regression checks passed
# utils-regressions: 110 passed, 102 warnings
```

Warnings were the existing optional `numba`, HENDRICS NetCDF fallback, Stingray
time sorting, HENDRICS FITS lightcurve, low-segment RMS, Bootstrap simulation,
cross-spectrum low-`n_ave`/sqrt, lightcurve variance, and phase-lag
low-`n_ave` warnings.

## Known Gaps

- Future slices should add Joined/divided lightcurve coverage for unequal
  lightcurve durations. Background subtraction is covered separately.
