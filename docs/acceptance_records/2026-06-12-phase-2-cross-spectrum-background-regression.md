# Phase 2 Acceptance Record: Cross Spectrum Background Regression

Date: 2026-06-12

## Scope

This slice deepens Cross spectrum engine regression coverage for background
subtraction.

## Change

- Added `test_get_cross_spectrum_applies_background_subtraction` in
  `src/test/python/test/utils/test_dave_engine.py`.
- The test reuses the generated decimated event background fixture to keep the
  source and background time ranges compatible.
- The test calls `DaveEngine.get_cross_spectrum` directly with the existing
  `test.evt` source fixture for both inputs and a temporary event background
  file for both background inputs.
- The test verifies:
  - the six-section result shape expected by the GUI/API contract;
  - the frequency grid;
  - representative background-subtracted power and power-error values;
  - zero lag values and unit coherence for identical background-subtracted
    inputs;
  - duration and empty warning payload.

## Acceptance Criteria

- Cross spectrum has direct engine-level numeric coverage for background
  subtraction.
- The existing identical-input, external-GTI, filtered-second-source, and
  fractional-normalization Cross spectrum regressions remain valid.
- The full Phase 2/L4 science regression runner passes.

## Validation

```bash
conda run -n dave-dev python -m py_compile src/test/python/test/utils/test_dave_engine.py
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py::test_get_cross_spectrum_applies_background_subtraction -q
# 1 passed, 5 warnings

conda run -n dave-dev python tools/run_science_regression_checks.py
# science-runner-tests: 18 passed
# model-regressions: 23 passed, 2 warnings
# utils-regressions: 92 passed, 68 warnings
# science regression checks passed
```

Warnings were the existing optional `numba`, HENDRICS NetCDF fallback, Stingray
time sorting, HENDRICS FITS lightcurve, low-segment RMS, Bootstrap simulation,
cross-spectrum low-`n_ave`/sqrt, and phase-lag low-`n_ave` warnings.

## Known Gaps

- Core Cross spectrum engine paths now have direct coverage for the baseline
  identical-input spectrum, averaged external GTI input, filtered second source,
  fractional normalization, and background subtraction.
