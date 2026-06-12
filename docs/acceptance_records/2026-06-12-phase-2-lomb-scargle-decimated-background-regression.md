# Phase 2 Acceptance Record: Lomb-Scargle Decimated Background Regression

Date: 2026-06-12

## Scope

This slice expands Lomb-Scargle engine regression coverage from equal
source/background subtraction to a non-identical decimated background fixture.

## Change

- Added
  `test_get_lomb_scargle_results_applies_decimated_background_subtraction` in
  `src/test/python/test/utils/test_dave_engine.py`.
- The test calls `DaveEngine.get_lomb_scargle_results` against `test.evt` with a
  generated background event file containing every fourth source event.
- The test verifies:
  - the four-section result shape expected by the GUI/API contract;
  - the existing frequency grid;
  - representative non-zero background-subtracted Lomb-Scargle power values;
  - duration and warning payload fields.

## Acceptance Criteria

- Lomb-Scargle has direct engine-level numeric coverage for a non-identical
  source/background pair.
- Existing Lomb-Scargle regressions for default parameters, frequency ranges,
  sampling density, external GTIs, PSD normalization, and equal-background
  subtraction remain valid.

## Validation

```bash
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py::test_get_lomb_scargle_results_applies_decimated_background_subtraction -q
# 1 passed, 3 warnings

conda run -n dave-dev python -m py_compile src/test/python/test/utils/test_dave_engine.py
# passed

conda run -n dave-dev python tools/run_science_regression_checks.py
# science regression checks passed
# utils-regressions: 114 passed, 106 warnings
```

Warnings were the existing optional `numba`, HENDRICS NetCDF fallback, Stingray
time sorting, HENDRICS FITS lightcurve, low-segment RMS, Bootstrap simulation,
cross-spectrum low-`n_ave`/sqrt, lightcurve variance, and phase-lag
low-`n_ave` warnings.

## Known Gaps

- BACKSCAL-specific Lomb-Scargle scaling is covered by
  `2026-06-12-phase-2-lomb-scargle-backscale-background-regression.md`.
