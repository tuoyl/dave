# Phase 2 Acceptance Record: Phaseogram Binary Correction Regression

Date: 2026-06-12

## Scope

This slice deepens Phaseogram engine regression coverage for binary-orbit time
delay correction.

## Change

- Added `test_get_phaseogram_applies_binary_time_delay_correction` in
  `src/test/python/test/utils/test_dave_engine.py`.
- The test calls `DaveEngine.get_phaseogram` directly against the existing
  `test.evt` fixture with non-zero binary parameters:
  `[orbital_period, asini, t0]`.
- The test verifies:
  - the six-section result shape expected by the GUI/API contract;
  - phaseogram matrix row and column dimensions;
  - representative phaseogram counts from multiple time rows after binary delay
    correction;
  - shifted time-bin edges, profile values, and Poisson confidence interval
    payload.

## Acceptance Criteria

- Phaseogram has direct engine-level numeric coverage for the binary correction
  path.
- Existing Phaseogram regressions for default binning, alternate binning, and
  frequency derivatives remain valid.
- The full Phase 2/L4 science regression runner passes.

## Validation

```bash
conda run -n dave-dev python -m py_compile src/test/python/test/utils/test_dave_engine.py
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py::test_get_phaseogram_applies_binary_time_delay_correction -q
# 1 passed, 3 warnings

conda run -n dave-dev python tools/run_science_regression_checks.py
# science-runner-tests: 18 passed
# model-regressions: 23 passed, 2 warnings
# utils-regressions: 69 passed, 34 warnings
# science regression checks passed
```

Warnings were the existing optional `numba`, HENDRICS NetCDF fallback, Stingray
time sorting, HENDRICS FITS lightcurve, low-segment RMS, Bootstrap simulation,
cross-spectrum, and phase-lag low-`n_ave` warnings.

## Known Gaps

- External GTI filtering is now covered by
  `2026-06-12-phase-2-phaseogram-external-gti-regression.md`.
- Current background no-op compatibility behavior is now covered by
  `2026-06-12-phase-2-phaseogram-background-noop-regression.md`.
- Future science-design work should decide whether Phaseogram should implement
  real background correction.
