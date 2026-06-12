# Phase 2 Acceptance Record: Phaseogram External GTI Regression

Date: 2026-06-12

## Scope

This slice deepens Phaseogram engine regression coverage for external GTI
dataset filtering.

## Change

- Added `test_get_phaseogram_applies_external_gti_dataset` in
  `src/test/python/test/utils/test_dave_engine.py`.
- The test calls `DaveEngine.get_phaseogram` directly against `test.evt` while
  passing `test_Gtis.evt` as `gti_destination`.
- The test verifies:
  - the six-section result shape expected by the GUI/API contract;
  - phaseogram matrix row and column dimensions;
  - representative phaseogram counts after applying the external GTI dataset;
  - shifted time-bin edges, profile values, and Poisson confidence interval
    payload.

## Acceptance Criteria

- Phaseogram has direct engine-level numeric coverage for the external GTI
  filtering path.
- Existing Phaseogram regressions for default binning, alternate binning,
  frequency derivatives, and binary correction remain valid.
- The full Phase 2/L4 science regression runner passes.

## Validation

```bash
conda run -n dave-dev python -m py_compile src/test/python/test/utils/test_dave_engine.py
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py::test_get_phaseogram_applies_external_gti_dataset -q
# 1 passed, 3 warnings

conda run -n dave-dev python tools/run_science_regression_checks.py
# science-runner-tests: 18 passed
# model-regressions: 23 passed, 2 warnings
# utils-regressions: 70 passed, 35 warnings
# science regression checks passed
```

Warnings were the existing optional `numba`, HENDRICS NetCDF fallback, Stingray
time sorting, HENDRICS FITS lightcurve, low-segment RMS, Bootstrap simulation,
cross-spectrum, and phase-lag low-`n_ave` warnings.

## Known Gaps

- Current background no-op compatibility behavior is now covered by
  `2026-06-12-phase-2-phaseogram-background-noop-regression.md`.
- Future science-design work should decide whether Phaseogram should implement
  real background correction.
