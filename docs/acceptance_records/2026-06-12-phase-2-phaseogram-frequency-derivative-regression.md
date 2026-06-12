# Phase 2 Acceptance Record: Phaseogram Frequency Derivative Regression

Date: 2026-06-12

## Scope

This slice deepens Phaseogram engine regression coverage for non-zero
frequency-derivative parameters.

## Change

- Added `test_get_phaseogram_respects_frequency_derivatives` in
  `src/test/python/test/utils/test_dave_engine.py`.
- The test calls `DaveEngine.get_phaseogram` directly against the existing
  `test.evt` fixture with non-zero `fdot` and `fddot`.
- The test verifies:
  - the six-section result shape expected by the GUI/API contract;
  - phaseogram matrix row and column dimensions;
  - representative phaseogram counts from multiple time rows after frequency
    derivatives are applied;
  - phase edges, time edges, profile values, and Poisson confidence interval
    payload.

## Acceptance Criteria

- Phaseogram has direct engine-level numeric coverage for non-zero frequency
  derivatives.
- The existing default and alternate-binning Phaseogram regressions remain
  valid.
- The full Phase 2/L4 science regression runner passes.

## Validation

```bash
conda run -n dave-dev python -m py_compile src/test/python/test/utils/test_dave_engine.py
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py::test_get_phaseogram_respects_frequency_derivatives -q
# 1 passed, 3 warnings

conda run -n dave-dev python tools/run_science_regression_checks.py
# science-runner-tests: 18 passed
# model-regressions: 23 passed, 2 warnings
# utils-regressions: 68 passed, 33 warnings
# science regression checks passed
```

Warnings were the existing optional `numba`, HENDRICS NetCDF fallback, Stingray
time sorting, HENDRICS FITS lightcurve, low-segment RMS, Bootstrap simulation,
cross-spectrum, and phase-lag low-`n_ave` warnings.

## Known Gaps

- Binary time-delay correction is now covered by
  `2026-06-12-phase-2-phaseogram-binary-correction-regression.md`.
- External GTI filtering is now covered by
  `2026-06-12-phase-2-phaseogram-external-gti-regression.md`.
- Current background no-op compatibility behavior is now covered by
  `2026-06-12-phase-2-phaseogram-background-noop-regression.md`.
- Future science-design work should decide whether Phaseogram should implement
  real background correction.
