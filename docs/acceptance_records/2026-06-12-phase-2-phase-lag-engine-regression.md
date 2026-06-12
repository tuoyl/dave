# Phase 2 Acceptance Record: Phase-lag Engine Regression

Date: 2026-06-12

## Scope

Lag-energy/phase-lag workflow already had adapter coverage and API-route
contract coverage. This slice adds direct engine-level numeric coverage for
`DaveEngine.get_phase_lag_spectrum` using RMF-enriched event data.

## Change

- Added `test_get_phase_lag_spectrum_returns_rmf_enriched_energy_bands` in
  `src/test/python/test/utils/test_dave_engine.py`.
- The test creates a deterministic minimal RMF file, applies it to `test.evt`,
  then calls `DaveEngine.get_phase_lag_spectrum` directly.
- The test verifies:
  - the five-section result shape expected by the GUI/API contract;
  - RMF energy band centers `[128.0, 384.0, 640.0, 896.0]`;
  - representative phase-lag values;
  - representative phase-lag error values;
  - duration, warning list, and frequency range.
- Updated `SCIENCE_WORKFLOW_COVERAGE` so Lag-energy spectrum now references the
  engine regression test in addition to adapter and API route coverage.

## Acceptance Criteria

- Lag-energy/phase-lag has direct engine-level numeric coverage after RMF
  enrichment.
- The workflow coverage inventory reflects the deeper phase-lag coverage.
- The full Phase 2/L4 science regression runner passes.

## Validation

```bash
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py::test_get_phase_lag_spectrum_returns_rmf_enriched_energy_bands -q
# 1 passed, 4 warnings

conda run -n dave-dev python -m pytest src/test/python/test/tools/test_run_science_regression_checks.py -q
# 18 passed

conda run -n dave-dev python tools/run_science_regression_checks.py --list-workflows
# Lag-energy spectrum lists engine, adapter, and API route coverage

conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py -q
# 11 passed, 17 warnings

conda run -n dave-dev python tools/run_science_regression_checks.py
# science-runner-tests: 18 passed
# model-regressions: 23 passed, 2 warnings
# utils-regressions: 56 passed, 19 warnings
```

Warnings were the existing optional `numba`, HENDRICS NetCDF fallback, Stingray
time sorting, HENDRICS FITS lightcurve, low-segment RMS, Bootstrap simulation,
and phase-lag low-`n_ave` warnings.

## Known Gaps

- The direct engine regression covers the current RMF-enriched fixture path.
  External single-interval GTI and alternate frequency range behavior are now
  covered separately. Current background no-op behavior is now covered
  separately. Future slices should add phase-lag coverage for alternate segment
  sizes, and a future science-design slice should define real background-aware
  phase-lag semantics.
