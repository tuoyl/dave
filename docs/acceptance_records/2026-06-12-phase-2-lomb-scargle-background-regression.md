# Phase 2 Acceptance Record: Lomb-Scargle Background Regression

Date: 2026-06-12

## Scope

This slice deepens Lomb-Scargle engine regression coverage for background
subtraction inputs.

## Change

- Added `test_get_lomb_scargle_results_applies_background_subtraction` in
  `src/test/python/test/utils/test_dave_engine.py`.
- The test calls `DaveEngine.get_lomb_scargle_results` directly against
  `test.evt` while passing the same event fixture as `bck_destination`.
- The test verifies:
  - the four-section result shape expected by the GUI/API contract;
  - the frequency grid remains compatible with the default request;
  - background-subtracted power values are zero for this equal source/background
    fixture setup;
  - duration and warning payload fields.

## Acceptance Criteria

- Lomb-Scargle has direct engine-level numeric coverage for background
  subtraction inputs.
- Existing Lomb-Scargle regressions for default parameters, PSD normalization,
  explicit frequency ranges, sampling density, and external GTI filtering remain
  valid.
- The full Phase 2/L4 science regression runner passes.

## Validation

```bash
conda run -n dave-dev python -m py_compile src/test/python/test/utils/test_dave_engine.py
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py::test_get_lomb_scargle_results_applies_background_subtraction -q
# 1 passed, 3 warnings

conda run -n dave-dev python tools/run_science_regression_checks.py
# science-runner-tests: 18 passed
# model-regressions: 23 passed, 2 warnings
# utils-regressions: 76 passed, 41 warnings
# science regression checks passed
```

Warnings were the existing optional `numba`, HENDRICS NetCDF fallback, Stingray
time sorting, HENDRICS FITS lightcurve, low-segment RMS, Bootstrap simulation,
cross-spectrum, and phase-lag low-`n_ave` warnings.

## Known Gaps

- Non-identical source/background rates are covered by
  `2026-06-12-phase-2-lomb-scargle-decimated-background-regression.md`.
- BACKSCAL-specific scaling is covered by
  `2026-06-12-phase-2-lomb-scargle-backscale-background-regression.md`.
