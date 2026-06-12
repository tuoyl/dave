# Phase 2 Acceptance Record: Covariance Engine Regression

Date: 2026-06-12

## Scope

Covariance spectrum already had adapter coverage and API-route contract
coverage. This slice adds direct engine-level numeric coverage for
`DaveEngine.get_covariance_spectrum` using RMF-enriched event data.

## Change

- Added `test_get_covariance_spectrum_returns_rmf_enriched_energy_bands` in
  `src/test/python/test/utils/test_dave_engine.py`.
- The test creates a deterministic minimal RMF file, applies it to `test.evt`,
  then calls `DaveEngine.get_covariance_spectrum` directly.
- The test verifies:
  - the two-section result shape expected by the GUI/API contract;
  - RMF energy band centers `[128.0, 384.0, 640.0, 896.0]`;
  - representative covariance values;
  - representative covariance error values.
- Updated `SCIENCE_WORKFLOW_COVERAGE` so Covariance spectrum now references the
  engine regression test in addition to adapter and API route coverage.

## Acceptance Criteria

- Covariance spectrum has direct engine-level numeric coverage after RMF
  enrichment.
- The workflow coverage inventory reflects the deeper covariance coverage.
- The full Phase 2/L4 science regression runner passes.

## Validation

```bash
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py::test_get_covariance_spectrum_returns_rmf_enriched_energy_bands -q
# 1 passed, 3 warnings

conda run -n dave-dev python -m pytest src/test/python/test/tools/test_run_science_regression_checks.py -q
# 18 passed

conda run -n dave-dev python tools/run_science_regression_checks.py --list-workflows
# Covariance spectrum lists engine, adapter, and API route coverage

conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py -q
# 10 passed, 15 warnings

conda run -n dave-dev python tools/run_science_regression_checks.py
# science-runner-tests: 18 passed
# model-regressions: 23 passed, 2 warnings
# utils-regressions: 55 passed, 17 warnings
```

Warnings were the existing optional `numba`, HENDRICS NetCDF fallback, Stingray
time sorting, HENDRICS FITS lightcurve, low-segment RMS, and Bootstrap
simulation warnings.

## Known Gaps

- Phase-lag direct engine-level numeric coverage is now tracked in
  `2026-06-12-phase-2-phase-lag-engine-regression.md`; follow-on frequency
  range, segment-size, external-GTI, and background no-op phase-lag regressions
  are recorded in their dedicated Phase 2 acceptance records.
