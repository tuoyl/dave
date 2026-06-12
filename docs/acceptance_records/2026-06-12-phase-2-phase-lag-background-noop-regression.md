# Phase 2 Acceptance Record: Phase-lag Background No-op Regression

Date: 2026-06-12

## Scope

This slice locks the current legacy behavior for Lag-energy/phase-lag when
callers pass a background file. `DaveEngine.get_phase_lag_spectrum` accepts
`bck_destination`, but the plotted lag-energy values are currently computed from
the RMF-enriched source event list and are unchanged by a background input.

## Change

- Added `test_get_phase_lag_spectrum_preserves_legacy_background_noop_behavior`
  in `src/test/python/test/utils/test_dave_engine.py`.
- The test creates a deterministic minimal RMF, applies it to `test.evt` and a
  generated decimated background event file, then calls phase-lag once without
  background and once with `bck_destination`.
- The test verifies that the full five-section plotted result contract is
  unchanged.

## Acceptance Criteria

- Phase-lag has direct engine-level coverage for current background-input
  behavior.
- The test makes the no-op explicit so future work can distinguish accidental
  background regressions from an intentional science-design change.
- The RMF-enriched phase-lag baseline regression remains valid.

## Validation

```bash
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py::test_get_phase_lag_spectrum_preserves_legacy_background_noop_behavior -q
# 1 passed, 4 warnings

conda run -n dave-dev python tools/run_science_regression_checks.py
# science-runner-tests: 18 passed
# model-regressions: 23 passed, 2 warnings
# utils-regressions: 102 passed, 90 warnings
```

Warnings were the existing optional `numba`, HENDRICS NetCDF fallback, Stingray
time sorting, HENDRICS FITS lightcurve, low-segment RMS, Bootstrap simulation,
and low-`n_ave` phase-lag/cross-spectrum warnings.

## Known Gaps

- This slice intentionally preserves existing no-op behavior. A future science
  design slice should decide whether phase-lag should apply event weighting,
  lightcurve subtraction, BACKSCAL scaling, or another background-aware
  convention.
- Future slices should add phase-lag coverage for alternate segment sizes.
