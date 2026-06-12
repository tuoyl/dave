# Phase 2 Acceptance Record: Dynamical Engine Regression

Date: 2026-06-12

## Scope

Dynamical spectrum already had adapter coverage and API-route contract coverage.
This slice adds direct engine-level numeric coverage for
`DaveEngine.get_dynamical_spectrum`.

## Change

- Added `test_get_dynamical_spectrum_returns_filtered_frequency_grid` in
  `src/test/python/test/utils/test_dave_engine.py`.
- The test calls `DaveEngine.get_dynamical_spectrum` directly against the
  existing `test.evt` fixture using the same segment, frequency, and
  normalization settings as the API contract test.
- The test verifies:
  - the five-section result shape expected by the GUI/API contract;
  - the filtered frequency grid `[0.007812, 0.015625]`;
  - representative per-time-bin power arrays;
  - representative time bins and full time-bin count;
  - duration and GTI-splitting warning payload.
- Updated `SCIENCE_WORKFLOW_COVERAGE` so Dynamical spectrum now references the
  engine regression test in addition to adapter and API route coverage.

## Acceptance Criteria

- Dynamical spectrum has direct engine-level numeric coverage.
- The workflow coverage inventory reflects the deeper dynamical spectrum
  coverage.
- The full Phase 2/L4 science regression runner passes.

## Validation

```bash
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py::test_get_dynamical_spectrum_returns_filtered_frequency_grid -q
# 1 passed, 3 warnings

conda run -n dave-dev python -m pytest src/test/python/test/tools/test_run_science_regression_checks.py -q
# 18 passed

conda run -n dave-dev python tools/run_science_regression_checks.py --list-workflows
# Dynamical spectrum lists engine, adapter, and API route coverage

conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py -q
# 12 passed, 18 warnings

conda run -n dave-dev python tools/run_science_regression_checks.py
# science-runner-tests: 18 passed
# model-regressions: 23 passed, 2 warnings
# utils-regressions: 57 passed, 20 warnings
```

Warnings were the existing optional `numba`, HENDRICS NetCDF fallback, Stingray
time sorting, HENDRICS FITS lightcurve, low-segment RMS, Bootstrap simulation,
and phase-lag low-`n_ave` warnings.

## Known Gaps

- The direct engine regression covers the current fixture frequency-grid path.
- Explicit frequency-range filtering is now covered by
  `2026-06-12-phase-2-dynamical-frequency-range-regression.md`.
- Alternate segment-size handling is now covered by
  `2026-06-12-phase-2-dynamical-segment-size-regression.md`.
- External GTI handling is now covered by
  `2026-06-12-phase-2-dynamical-external-gti-regression.md`.
- Background input handling is now covered by
  `2026-06-12-phase-2-dynamical-background-regression.md`.
