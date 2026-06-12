# Phase 2 Acceptance Record: Lightcurve Filter Regression

Date: 2026-06-12

## Scope

This slice expands direct Light curve generation coverage for GUI-provided
event filters.

## Change

- Added `test_get_lightcurve_applies_event_filters_to_rate_and_baseline` in
  `src/test/python/test/utils/test_dave_engine.py`.
- The test calls `DaveEngine.get_lightcurve` against `test.evt` with a PHA
  filter `[0, 512]`.
- The test verifies:
  - the 23-section result shape expected by the GUI/API contract;
  - 64-bin time, count-rate, and error arrays after filtering;
  - GTI start/stop payload values;
  - representative filtered baseline and mean-flux arrays;
  - empty long-term-variability and warning payloads.

## Acceptance Criteria

- Lightcurve generation applies event filters before building the plotted
  rate/error arrays.
- Baseline and mean-flux arrays are computed from the filtered lightcurve.
- The unfiltered baseline lightcurve regression remains valid.

## Validation

```bash
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py::test_get_lightcurve_applies_event_filters_to_rate_and_baseline -q
# 1 passed, 3 warnings

conda run -n dave-dev python tools/run_science_regression_checks.py
# science-runner-tests: 18 passed
# model-regressions: 23 passed, 2 warnings
# utils-regressions: 104 passed, 93 warnings
```

Warnings were the existing optional `numba`, HENDRICS NetCDF fallback, and
Stingray time sorting, HENDRICS FITS lightcurve, low-segment RMS, Bootstrap
simulation, and low-`n_ave` phase-lag/cross-spectrum warnings.

## Known Gaps

- External GTI input is now covered separately. Future slices should add Light
  curve generation coverage for background subtraction and FITS lightcurve
  inputs. Explicit variance options are now covered separately.
