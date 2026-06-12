# Phase 2 Acceptance Record: Power Spectrum Fractional Normalization Regression

Date: 2026-06-12

## Scope

This slice deepens Power spectrum engine regression coverage for an alternate
normalization mode.

## Change

- Added `test_get_power_density_spectrum_respects_fractional_normalization` in
  `src/test/python/test/utils/test_dave_engine.py`.
- The test calls `DaveEngine.get_power_density_spectrum` directly against the
  existing `test.evt` fixture using single-segment fractional normalization.
- The test verifies:
  - the four-section result shape expected by the GUI/API contract;
  - the frequency grid shared with the default fixture path;
  - representative fractional-normalized power and power-error values;
  - duration and empty warning payload.

## Acceptance Criteria

- Power spectrum has direct engine-level numeric coverage for fractional
  normalization.
- The existing default, external-GTI, and rebinning Power spectrum regressions
  remain valid.
- The full Phase 2/L4 science regression runner passes.

## Validation

```bash
conda run -n dave-dev python -m py_compile src/test/python/test/utils/test_dave_engine.py
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py::test_get_power_density_spectrum_respects_fractional_normalization -q
# 1 passed, 3 warnings

conda run -n dave-dev python tools/run_science_regression_checks.py
# science-runner-tests: 18 passed
# model-regressions: 23 passed, 2 warnings
# utils-regressions: 87 passed, 52 warnings
# science regression checks passed
```

Warnings were the existing optional `numba`, HENDRICS NetCDF fallback, Stingray
time sorting, HENDRICS FITS lightcurve, low-segment RMS, Bootstrap simulation,
cross-spectrum, and phase-lag low-`n_ave` warnings.

## Known Gaps

- Background subtraction is now covered by
  `2026-06-12-phase-2-power-spectrum-background-regression.md`.
