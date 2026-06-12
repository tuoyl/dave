# Phase 2 Acceptance Record: Phase-lag External GTI Regression

Date: 2026-06-12

## Scope

This slice expands Lag-energy/phase-lag coverage for the GUI path where the
user provides an external GTI file.

## Change

- Added `test_get_phase_lag_spectrum_uses_external_single_gti` in
  `src/test/python/test/utils/test_dave_engine.py`.
- The test creates a deterministic minimal RMF, applies it to `test.evt`, and
  passes the same FITS fixture as the external single-interval GTI source.
- The test verifies:
  - the five-section phase-lag result shape expected by the GUI/API contract;
  - RMF energy band centers;
  - representative phase-lag values and errors;
  - external-GTI duration `[1017.783001]`;
  - empty warnings and requested frequency range.

## Acceptance Criteria

- Phase-lag accepts an external single-interval GTI through the direct engine
  path.
- Phase-lag recomputes values for the external-GTI path instead of silently
  reusing the default fixture duration.
- The RMF-enriched phase-lag baseline regression remains valid.

## Validation

```bash
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py::test_get_phase_lag_spectrum_uses_external_single_gti -q
# 1 passed, 4 warnings

conda run -n dave-dev python tools/run_science_regression_checks.py
# science-runner-tests: 18 passed
# model-regressions: 23 passed, 2 warnings
# utils-regressions: 100 passed, 86 warnings
```

Warnings were the existing optional `numba`, HENDRICS NetCDF fallback, Stingray
time sorting, HENDRICS FITS lightcurve, low-segment RMS, Bootstrap simulation,
and low-`n_ave` phase-lag/cross-spectrum warnings.

## Known Gaps

- Alternate frequency range behavior is now covered separately. Future slices
  should add phase-lag coverage for alternate segment sizes.
- Current background no-op behavior is now covered separately; implementing
  real background-aware phase-lag semantics remains a future science-design
  slice.
- Multi-interval GTIs still need a separate design decision because single-PDS
  Stingray paths can require one contiguous GTI interval.
