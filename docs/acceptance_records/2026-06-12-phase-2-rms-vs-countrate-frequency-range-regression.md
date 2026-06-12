# Phase 2 Acceptance Record: RMS-vs-countrate Frequency Range Regression

Date: 2026-06-12

## Scope

This slice expands RMS-vs-countrate coverage beyond the baseline low-frequency
window and verifies that the direct engine path respects a user-selected
frequency range.

## Change

- Added `test_get_rms_vs_countrate_respects_frequency_range` in
  `src/test/python/test/utils/test_dave_engine.py`.
- The test creates a deterministic minimal RMF, applies it to `test.evt`, and
  calls `DaveEngine.get_rms_vs_countrate` with frequency range `[0.02, 0.04]`.
- The test verifies:
  - the six-section result shape expected by the GUI/API contract;
  - sorted count-rate bins;
  - representative RMS values and errors for the alternate frequency window;
  - duration, empty warnings, returned frequency range, and positive finite
    automatic white-noise estimate.

## Acceptance Criteria

- RMS-vs-countrate propagates the requested frequency range into the result.
- RMS-vs-countrate recomputes RMS values and errors for the alternate frequency
  range instead of silently reusing the baseline `[0.001, 0.02]` behavior.
- The RMF-enriched RMS-vs-countrate baseline regression remains valid.

## Validation

```bash
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py::test_get_rms_vs_countrate_respects_frequency_range -q
# 1 passed, 4 warnings

conda run -n dave-dev python tools/run_science_regression_checks.py
# science-runner-tests: 18 passed
# model-regressions: 23 passed, 2 warnings
# utils-regressions: 95 passed, 74 warnings
```

Warnings were the existing optional `numba`, HENDRICS NetCDF fallback, Stingray
time sorting, HENDRICS FITS lightcurve, low-segment RMS, Bootstrap simulation,
and low-`n_ave` cross-spectrum warnings.

## Known Gaps

- Current background no-op behavior is now covered by
  `2026-06-12-phase-2-rms-background-noop-regression.md`; implementing real
  background-aware RMS semantics remains a future science-design slice.
- Multi-interval GTIs still need a separate design decision because single-PDS
  Stingray paths can require one contiguous GTI interval.
