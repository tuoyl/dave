# Phase 2 Acceptance Record: Lightcurve Background Regression

Date: 2026-06-12

## Scope

This slice expands direct Light curve generation coverage for background
subtraction.

## Change

- Added `test_get_lightcurve_applies_background_subtraction` in
  `src/test/python/test/utils/test_dave_engine.py`.
- The test creates a generated decimated background event file from `test.evt`
  and passes it as `bck_destination`.
- The test disables baseline and mean-flux smoothing so the assertions focus on
  the background-subtracted lightcurve.
- The test verifies:
  - the 23-section result shape expected by the GUI/API contract;
  - 64-bin time, background-subtracted count-rate, and error arrays;
  - source GTI start/stop payload values;
  - empty baseline, mean-flux, long-term-variability, and warning payloads.

## Acceptance Criteria

- Lightcurve generation applies event background subtraction through the direct
  engine path.
- The background-subtracted rate and error arrays have stable representative
  numeric values for the fixture.
- The unfiltered baseline lightcurve regression remains valid.

## Validation

```bash
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py::test_get_lightcurve_applies_background_subtraction -q
# 1 passed, 3 warnings

conda run -n dave-dev python tools/run_science_regression_checks.py
# science-runner-tests: 18 passed
# model-regressions: 23 passed, 2 warnings
# utils-regressions: 107 passed, 99 warnings
```

Warnings were the existing optional `numba`, HENDRICS NetCDF fallback, and
Stingray time sorting, HENDRICS FITS lightcurve, low-segment RMS, Bootstrap
simulation, Stingray lightcurve deprecation warnings, fractional-RMS sqrt, and
low-`n_ave` phase-lag/cross-spectrum warnings.

## Known Gaps

- Future slices should add Light curve generation coverage for FITS lightcurve
  inputs.
