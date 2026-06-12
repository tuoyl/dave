# Phase 2 Acceptance Record: Joined/Divided Four-color Regression

Date: 2026-06-12

## Scope

This slice expands direct Joined/divided lightcurve coverage for the four-color
branch in `DaveEngine.get_divided_lightcurves_from_colors`.

## Change

- Added `test_get_divided_lightcurves_from_four_colors_returns_two_ratio_grids`
  in `src/test/python/test/utils/test_dave_engine.py`.
- The test calls `DaveEngine.get_divided_lightcurves_from_colors` against
  `test.evt` with four PHA color bands:
  - `Color_A`: `[1, 256]`
  - `Color_B`: `[257, 512]`
  - `Color_C`: `[513, 768]`
  - `Color_D`: `[769, 1024]`
- The test verifies:
  - the five-section result shape expected by the GUI/API contract;
  - two color-ratio series and propagated errors;
  - the shared 64-bin time series;
  - the current four-color branch behavior where GTI payload sections are empty.

## Acceptance Criteria

- The four-color branch has direct engine-level numeric coverage.
- Both color ratios have stable representative values and propagated errors.
- The existing two-color divided-lightcurve regression remains valid.

## Validation

```bash
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py::test_get_divided_lightcurves_from_four_colors_returns_two_ratio_grids -q
# 1 passed, 3 warnings

conda run -n dave-dev python tools/run_science_regression_checks.py
# science-runner-tests: 18 passed
# model-regressions: 23 passed, 2 warnings
# utils-regressions: 109 passed, 101 warnings
```

Warnings were the existing optional `numba`, HENDRICS NetCDF fallback, and
Stingray time sorting, HENDRICS FITS lightcurve, low-segment RMS, Bootstrap
simulation, lightcurve deprecations, fractional-RMS sqrt, and low-`n_ave`
phase-lag/cross-spectrum warnings.

## Known Gaps

- Future slices should add Joined/divided lightcurve coverage for unequal
  lightcurve durations, background subtraction, and user filters.
