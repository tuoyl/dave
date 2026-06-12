# Phase 2 Acceptance Record: Lightcurve FITS Input Regression

Date: 2026-06-12

## Scope

This slice expands direct Light curve generation coverage for FITS lightcurve
inputs.

## Change

- Added `test_get_lightcurve_reads_fits_lightcurve_input` in
  `src/test/python/test/utils/test_dave_engine.py`.
- The test calls `DaveEngine.get_lightcurve` against the existing
  `Test_Input_2.lc` FITS lightcurve fixture with baseline and mean-flux
  smoothing disabled.
- The test verifies:
  - the 23-section result shape expected by the GUI/API contract;
  - 10451-bin time, count-rate, and error arrays;
  - three GTI start/stop intervals from the lightcurve fixture;
  - empty baseline, mean-flux, and long-term-variability payloads;
  - the bin-size override warning emitted when the requested `dt=16` is
    replaced by the FITS lightcurve bin size `1.0`.

## Acceptance Criteria

- Lightcurve generation accepts FITS lightcurve datasets through the direct
  engine path.
- The returned time/rate/error and GTI payloads match the fixture.
- The existing event lightcurve regressions remain valid.

## Validation

```bash
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py::test_get_lightcurve_reads_fits_lightcurve_input -q
# 1 passed, 3 warnings

conda run -n dave-dev python tools/run_science_regression_checks.py
# science-runner-tests: 18 passed
# model-regressions: 23 passed, 2 warnings
# utils-regressions: 108 passed, 100 warnings
```

Warnings were the existing optional `numba`, HENDRICS NetCDF fallback, and
HENDRICS FITS lightcurve absolute-time warning, plus the broader existing
science-runner warnings from Stingray time sorting, low-segment RMS, Bootstrap
simulation, lightcurve deprecations, fractional-RMS sqrt, and low-`n_ave`
phase-lag/cross-spectrum paths.

## Known Gaps

- Light curve generation now has direct engine coverage for event input,
  filtered event input, external GTIs, background subtraction, explicit
  variance options, and FITS lightcurve input.
