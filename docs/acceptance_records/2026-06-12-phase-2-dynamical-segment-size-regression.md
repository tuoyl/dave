# Phase 2 Acceptance Record: Dynamical Segment Size Regression

Date: 2026-06-12

## Scope

This slice deepens Dynamical spectrum engine regression coverage for alternate
segment-size handling.

## Change

- Added `test_get_dynamical_spectrum_respects_alternate_segment_size` in
  `src/test/python/test/utils/test_dave_engine.py`.
- The test calls `DaveEngine.get_dynamical_spectrum` directly against the
  existing `test.evt` fixture with `segm_size=256`.
- The test verifies:
  - the five-section result shape expected by the GUI/API contract;
  - the segment-size-dependent frequency grid;
  - representative per-time-bin power arrays;
  - representative time bins and reduced time-bin count;
  - duration and GTI-splitting warning payload.

## Acceptance Criteria

- Dynamical spectrum has direct engine-level numeric coverage for alternate
  segment-size handling.
- The existing default-segment and frequency-range Dynamical spectrum
  regressions remain valid.
- The full Phase 2/L4 science regression runner passes.

## Validation

```bash
conda run -n dave-dev python -m py_compile src/test/python/test/utils/test_dave_engine.py
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py::test_get_dynamical_spectrum_respects_alternate_segment_size -q
# 1 passed, 3 warnings

conda run -n dave-dev python tools/run_science_regression_checks.py
# science-runner-tests: 18 passed
# model-regressions: 23 passed, 2 warnings
# utils-regressions: 81 passed, 46 warnings
# science regression checks passed
```

Warnings were the existing optional `numba`, HENDRICS NetCDF fallback, Stingray
time sorting, HENDRICS FITS lightcurve, low-segment RMS, Bootstrap simulation,
cross-spectrum, and phase-lag low-`n_ave` warnings.

## Known Gaps

- External GTI handling is now covered by
  `2026-06-12-phase-2-dynamical-external-gti-regression.md`.
- Background input handling is now covered by
  `2026-06-12-phase-2-dynamical-background-regression.md`.
