# Phase 2 Acceptance Record: Lightcurve External GTI Regression

Date: 2026-06-12

## Scope

This slice expands direct Light curve generation coverage for GUI-provided GTI
files.

## Change

- Added `test_get_lightcurve_uses_external_gti_ranges` in
  `src/test/python/test/utils/test_dave_engine.py`.
- The test calls `DaveEngine.get_lightcurve` against `test.evt` while using
  `test_Gtis.evt` as the external GTI source.
- The test verifies:
  - the 23-section result shape expected by the GUI/API contract;
  - 64-bin time, count-rate, and error arrays;
  - three external GTI start/stop intervals;
  - representative baseline and mean-flux arrays computed with the external
    GTI context;
  - empty long-term-variability and warning payloads.

## Acceptance Criteria

- Lightcurve generation accepts external GTI files through the direct engine
  path.
- The returned GTI payload reflects the external GTI intervals.
- The unfiltered baseline lightcurve regression remains valid.

## Validation

```bash
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py::test_get_lightcurve_uses_external_gti_ranges -q
# 1 passed, 3 warnings

conda run -n dave-dev python tools/run_science_regression_checks.py
# science-runner-tests: 18 passed
# model-regressions: 23 passed, 2 warnings
# utils-regressions: 105 passed, 94 warnings
```

Warnings were the existing optional `numba`, HENDRICS NetCDF fallback, and
Stingray time sorting, HENDRICS FITS lightcurve, low-segment RMS, Bootstrap
simulation, and low-`n_ave` phase-lag/cross-spectrum warnings.

## Known Gaps

- Explicit variance options and background subtraction are now covered
  separately. Future slices should add Light curve generation coverage for FITS
  lightcurve inputs.
