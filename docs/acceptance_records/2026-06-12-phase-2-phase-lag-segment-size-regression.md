# Phase 2 Acceptance Record: Phase-lag Segment Size Regression

Date: 2026-06-12

## Scope

This slice expands Lag-energy/phase-lag coverage for averaged spectra and
verifies that the direct engine path respects a user-selected segment size.

## Change

- Added `test_get_phase_lag_spectrum_respects_segment_size` in
  `src/test/python/test/utils/test_dave_engine.py`.
- The test creates a deterministic minimal RMF, applies it to `test.evt`, and
  calls `DaveEngine.get_phase_lag_spectrum` with `pds_type="Avg"` and
  `segm_size=64`.
- The test verifies:
  - the five-section result shape expected by the GUI/API contract;
  - RMF energy band centers;
  - representative phase-lag values and errors for the alternate averaged
    segment size;
  - duration, empty warnings, and returned frequency range.

## Acceptance Criteria

- Phase-lag covers the averaged spectrum path with a non-baseline segment size.
- Phase-lag recomputes values and errors for `segm_size=64` instead of silently
  reusing the baseline single-spectrum behavior.
- The RMF-enriched phase-lag baseline regression remains valid.

## Validation

```bash
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py::test_get_phase_lag_spectrum_respects_segment_size -q
# 1 passed, 4 warnings

conda run -n dave-dev python tools/run_science_regression_checks.py
# science-runner-tests: 18 passed
# model-regressions: 23 passed, 2 warnings
# utils-regressions: 103 passed, 92 warnings
```

Warnings were the existing optional `numba`, HENDRICS NetCDF fallback, Stingray
time sorting, HENDRICS FITS lightcurve, low-segment RMS, Bootstrap simulation,
and low-`n_ave` phase-lag/cross-spectrum warnings.

## Known Gaps

- Current background no-op behavior is covered by
  `2026-06-12-phase-2-phase-lag-background-noop-regression.md`; implementing
  real background-aware phase-lag semantics remains a future science-design
  slice.
- Multi-interval GTIs still need a separate design decision because single-PDS
  Stingray paths can require one contiguous GTI interval.
