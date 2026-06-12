# Phase 2 Acceptance Record: Lightcurve BACKSCAL Background Regression

Date: 2026-06-12

## Scope

This slice adds direct Light curve generation coverage for BACKSCAL-aware
background subtraction.

## Change

- Added `test_get_lightcurve_applies_backscale_background_scaling` in
  `src/test/python/test/utils/test_dave_engine.py`.
- The test creates temporary event FITS files from `test.evt`:
  - source `BACKSCAL=2`;
  - decimated background `BACKSCAL=4`.
- The test verifies:
  - the 23-section lightcurve response shape expected by the GUI/API contract;
  - representative BACKSCAL-scaled background-subtracted rate and error values;
  - the shared time grid and GTI payload;
  - no warning payload for the supported BACKSCAL path.

## Acceptance Criteria

- The shared background subtraction helper is covered through direct
  Light curve generation, not only a downstream analysis workflow.
- Fractional BACKSCAL ratios produce stable rate/error values without NumPy
  integer casting failures.
- Existing lightcurve and science workflow regressions remain valid.

## Validation

```bash
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py::test_get_lightcurve_applies_backscale_background_scaling -q
# 1 passed, 3 warnings

conda run -n dave-dev python -m py_compile src/test/python/test/utils/test_dave_engine.py
# passed

conda run -n dave-dev python tools/run_science_regression_checks.py
# science regression checks passed
# utils-regressions: 119 passed, 108 warnings
```

Warnings were the existing optional `numba`, HENDRICS NetCDF fallback, Stingray
time sorting, HENDRICS FITS lightcurve, low-segment RMS, Bootstrap simulation,
cross-spectrum low-`n_ave`/sqrt, lightcurve variance, and phase-lag
low-`n_ave` warnings.

## Known Gaps

- Dedicated BACKSCAL tests for every downstream workflow can still be added as
  targeted slices. This record covers the shared lightcurve subtraction path.
