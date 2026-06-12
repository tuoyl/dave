# Phase 2 Acceptance Record: Dynamical Background Regression

Date: 2026-06-12

## Scope

This slice fixes and covers Dynamical spectrum engine behavior when the GUI
passes a background event file.

## Change

- Updated `apply_background_to_lc` to preserve the source lightcurve `tseg`
  after Stingray lightcurve subtraction.
- Added `write_decimated_event_background` in
  `src/test/python/test/utils/test_dave_engine.py` to build a temporary
  same-time-range event background fixture from `test.evt`.
- Added `test_get_dynamical_spectrum_applies_background_subtraction`.
- The test calls `DaveEngine.get_dynamical_spectrum` directly with a source
  event file and a decimated event background file.
- The test verifies:
  - the five-section result shape expected by the GUI/API contract;
  - the filtered frequency grid;
  - representative background-subtracted per-time-bin power arrays;
  - representative time bins, duration, and warning payload.

## Acceptance Criteria

- Dynamical spectrum accepts an event background input without losing the
  source lightcurve duration metadata needed by Stingray.
- Dynamical spectrum returns stable numeric results for background-subtracted
  input.
- The existing default, frequency-range, segment-size, and external-GTI
  Dynamical spectrum regressions remain valid.
- The full Phase 2/L4 science regression runner passes.

## Validation

```bash
conda run -n dave-dev python -m py_compile src/main/python/utils/dave_engine.py src/test/python/test/utils/test_dave_engine.py
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py::test_get_dynamical_spectrum_applies_background_subtraction -q
# 1 passed, 3 warnings

conda run -n dave-dev python tools/run_science_regression_checks.py
# science-runner-tests: 18 passed
# model-regressions: 23 passed, 2 warnings
# utils-regressions: 83 passed, 48 warnings
# science regression checks passed
```

Warnings were the existing optional `numba`, HENDRICS NetCDF fallback, Stingray
time sorting, HENDRICS FITS lightcurve, low-segment RMS, Bootstrap simulation,
cross-spectrum, and phase-lag low-`n_ave` warnings.

## Known Gaps

- Core Dynamical spectrum engine paths now have direct coverage for the
  baseline frequency grid, explicit frequency range, alternate segment size,
  external GTI input, and background input.
