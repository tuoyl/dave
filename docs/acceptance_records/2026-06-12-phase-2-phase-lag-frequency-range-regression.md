# Phase 2 Acceptance Record: Phase-lag Frequency Range Regression

Date: 2026-06-12

## Scope

This slice expands Lag-energy/phase-lag coverage beyond the baseline
low-frequency window and verifies that the direct engine path respects a
user-selected frequency range.

## Change

- Added `test_get_phase_lag_spectrum_respects_frequency_range` in
  `src/test/python/test/utils/test_dave_engine.py`.
- The test creates a deterministic minimal RMF, applies it to `test.evt`, and
  calls `DaveEngine.get_phase_lag_spectrum` with frequency range `[0.02, 0.04]`.
- The test verifies:
  - the five-section result shape expected by the GUI/API contract;
  - RMF energy band centers;
  - representative phase-lag values and errors for the alternate frequency
    window;
  - duration, empty warnings, and returned frequency range.

## Acceptance Criteria

- Phase-lag propagates the requested frequency range into the result.
- Phase-lag recomputes values and errors for the alternate frequency range
  instead of silently reusing the baseline `[0.001, 0.02]` behavior.
- The RMF-enriched phase-lag baseline regression remains valid.

## Validation

```bash
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py::test_get_phase_lag_spectrum_respects_frequency_range -q
# 1 passed, 4 warnings

conda run -n dave-dev python tools/run_science_regression_checks.py
# science-runner-tests: 18 passed
# model-regressions: 23 passed, 2 warnings
# utils-regressions: 101 passed, 88 warnings
```

Warnings were the existing optional `numba`, HENDRICS NetCDF fallback, Stingray
time sorting, HENDRICS FITS lightcurve, low-segment RMS, Bootstrap simulation,
and low-`n_ave` phase-lag/cross-spectrum warnings.

## Known Gaps

- Future slices should add phase-lag coverage for alternate segment sizes.
- Current background no-op behavior is now covered separately; implementing
  real background-aware phase-lag semantics remains a future science-design
  slice.
- Multi-interval GTIs still need a separate design decision because single-PDS
  Stingray paths can require one contiguous GTI interval.
