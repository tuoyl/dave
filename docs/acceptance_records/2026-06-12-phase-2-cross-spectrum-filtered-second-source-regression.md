# Phase 2 Acceptance Record: Cross Spectrum Filtered Second Source Regression

Date: 2026-06-12

## Scope

This slice deepens Cross spectrum engine regression coverage for non-identical
source inputs.

## Change

- Added `test_get_cross_spectrum_handles_filtered_second_source` in
  `src/test/python/test/utils/test_dave_engine.py`.
- The test calls `DaveEngine.get_cross_spectrum` directly against the existing
  `test.evt` fixture for both source inputs, with a PHA filter applied only to
  the second source.
- The test verifies:
  - the six-section result shape expected by the GUI/API contract;
  - the frequency grid;
  - representative complex non-identical-input power and power-error arrays;
  - non-zero lag values from the filtered second source;
  - coherence, duration, and empty warning payload.

## Acceptance Criteria

- Cross spectrum has direct engine-level numeric coverage for non-identical
  source inputs.
- The existing identical-input and external-GTI Cross spectrum regressions
  remain valid.
- The full Phase 2/L4 science regression runner passes.

## Validation

```bash
conda run -n dave-dev python -m py_compile src/test/python/test/utils/test_dave_engine.py
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py::test_get_cross_spectrum_handles_filtered_second_source -q
# 1 passed, 6 warnings

conda run -n dave-dev python tools/run_science_regression_checks.py
# science-runner-tests: 18 passed
# model-regressions: 23 passed, 2 warnings
# utils-regressions: 90 passed, 62 warnings
# science regression checks passed
```

Warnings were the existing optional `numba`, HENDRICS NetCDF fallback, Stingray
time sorting, HENDRICS FITS lightcurve, low-segment RMS, Bootstrap simulation,
cross-spectrum low-`n_ave`/sqrt, and phase-lag low-`n_ave` warnings.

## Known Gaps

- Fractional normalization is now covered by
  `2026-06-12-phase-2-cross-spectrum-fractional-normalization-regression.md`.
- Background subtraction is now covered by
  `2026-06-12-phase-2-cross-spectrum-background-regression.md`.
