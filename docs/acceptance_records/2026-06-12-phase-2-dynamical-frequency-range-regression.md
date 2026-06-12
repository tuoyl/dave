# Phase 2 Acceptance Record: Dynamical Frequency Range Regression

Date: 2026-06-12

## Scope

This slice deepens Dynamical spectrum engine regression coverage for explicit
frequency-range filtering.

## Change

- Added `test_get_dynamical_spectrum_respects_narrow_frequency_range` in
  `src/test/python/test/utils/test_dave_engine.py`.
- The test calls `DaveEngine.get_dynamical_spectrum` directly against the
  existing `test.evt` fixture with a narrowed `freq_range=[0.01, 0.02]`.
- The test verifies:
  - the five-section result shape expected by the GUI/API contract;
  - the narrowed one-bin frequency grid;
  - representative per-time-bin power arrays;
  - representative time bins, duration, and GTI-splitting warning payload.

## Acceptance Criteria

- Dynamical spectrum has direct engine-level numeric coverage for explicit
  frequency-range filtering.
- The existing default-range Dynamical spectrum regression remains valid.
- The full Phase 2/L4 science regression runner passes.

## Validation

```bash
conda run -n dave-dev python -m py_compile src/test/python/test/utils/test_dave_engine.py
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py::test_get_dynamical_spectrum_respects_narrow_frequency_range -q
# 1 passed, 3 warnings

conda run -n dave-dev python tools/run_science_regression_checks.py
# science-runner-tests: 18 passed
# model-regressions: 23 passed, 2 warnings
# utils-regressions: 80 passed, 45 warnings
# science regression checks passed
```

Warnings were the existing optional `numba`, HENDRICS NetCDF fallback, Stingray
time sorting, HENDRICS FITS lightcurve, low-segment RMS, Bootstrap simulation,
cross-spectrum, and phase-lag low-`n_ave` warnings.

## Known Gaps

- Alternate segment-size handling is now covered by
  `2026-06-12-phase-2-dynamical-segment-size-regression.md`.
- External GTI handling is now covered by
  `2026-06-12-phase-2-dynamical-external-gti-regression.md`.
- Background input handling is now covered by
  `2026-06-12-phase-2-dynamical-background-regression.md`.
