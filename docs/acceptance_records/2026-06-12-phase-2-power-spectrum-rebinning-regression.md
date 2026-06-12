# Phase 2 Acceptance Record: Power Spectrum Rebinning Regression

Date: 2026-06-12

## Scope

This slice deepens Power spectrum engine regression coverage for the frequency
rebinning path controlled by `df`.

## Change

- Added `test_get_power_density_spectrum_rebins_frequency_grid` in
  `src/test/python/test/utils/test_dave_engine.py`.
- The test calls `DaveEngine.get_power_density_spectrum` directly against the
  existing `test.evt` fixture using single-segment Leahy normalization and
  `df=0.004`.
- The test verifies:
  - the four-section result shape expected by the GUI/API contract;
  - the rebinned seven-bin frequency grid;
  - representative rebinned power and power-error arrays;
  - duration and empty warning payload.

## Acceptance Criteria

- Power spectrum has direct engine-level numeric coverage for `df` rebinning.
- The existing default and external-GTI Power spectrum regressions remain valid.
- The full Phase 2/L4 science regression runner passes.

## Validation

```bash
conda run -n dave-dev python -m py_compile src/test/python/test/utils/test_dave_engine.py
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py::test_get_power_density_spectrum_rebins_frequency_grid -q
# 1 passed, 3 warnings

conda run -n dave-dev python tools/run_science_regression_checks.py
# science-runner-tests: 18 passed
# model-regressions: 23 passed, 2 warnings
# utils-regressions: 86 passed, 51 warnings
# science regression checks passed
```

Warnings were the existing optional `numba`, HENDRICS NetCDF fallback, Stingray
time sorting, HENDRICS FITS lightcurve, low-segment RMS, Bootstrap simulation,
cross-spectrum, and phase-lag low-`n_ave` warnings.

## Known Gaps

- Fractional normalization is now covered by
  `2026-06-12-phase-2-power-spectrum-fractional-normalization-regression.md`.
- Background subtraction is now covered by
  `2026-06-12-phase-2-power-spectrum-background-regression.md`.
