# Phase 2 Acceptance Record: Pulse Search Engine Regression

Date: 2026-06-12

## Scope

Pulse search already had adapter statistic coverage and API-route contract
coverage. This slice adds direct engine-level numeric coverage for
`DaveEngine.get_pulse_search`.

## Change

- Added `test_get_pulse_search_returns_frequency_statistic_grid` in
  `src/test/python/test/utils/test_dave_engine.py`.
- The test calls `DaveEngine.get_pulse_search` directly against the existing
  `test.evt` fixture using the GUI/API `z_n_search` pulse-search parameters.
- The test verifies:
  - the four-section result shape expected by the GUI/API contract;
  - the 20-bin frequency and statistic arrays;
  - representative frequency and Z-statistic values;
  - the empty candidate-frequency and candidate-statistic payloads.
- Updated `SCIENCE_WORKFLOW_COVERAGE` so Pulse search now references the engine
  regression test in addition to adapter and API route coverage.

## Acceptance Criteria

- Pulse search has direct engine-level numeric coverage.
- The workflow coverage inventory reflects the deeper Pulse search coverage.
- The full Phase 2/L4 science regression runner passes.

## Validation

```bash
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py::test_get_pulse_search_returns_frequency_statistic_grid -q
# 1 passed, 3 warnings

conda run -n dave-dev python -m pytest src/test/python/test/tools/test_run_science_regression_checks.py -q
# 18 passed

conda run -n dave-dev python tools/run_science_regression_checks.py --list-workflows
# Pulse search lists engine, adapter, and API route coverage

conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py -q
# 14 passed, 20 warnings

conda run -n dave-dev python tools/run_science_regression_checks.py
# science-runner-tests: 18 passed
# model-regressions: 23 passed, 2 warnings
# utils-regressions: 59 passed, 22 warnings
```

Warnings were the existing optional `numba`, HENDRICS NetCDF fallback, Stingray
time sorting, HENDRICS FITS lightcurve, low-segment RMS, Bootstrap simulation,
and phase-lag low-`n_ave` warnings.

## Known Gaps

- The direct engine regression covers the current `z_n_search` fixture path.
- Epoch-folding candidate detections are now covered by
  `2026-06-12-phase-2-pulse-search-epoch-folding-regression.md`.
- Alternate harmonic/bin settings are now covered by
  `2026-06-12-phase-2-pulse-search-alternate-binning-regression.md`.
- External GTI filtering is now covered by
  `2026-06-12-phase-2-pulse-search-external-gti-regression.md`.
- Current background no-op compatibility behavior is now covered by
  `2026-06-12-phase-2-pulse-search-background-noop-regression.md`.
- Future science-design work should decide whether Pulse search should
  implement real background-aware event weighting or subtraction semantics.
- Candidate threshold edge cases are covered by
  `2026-06-12-phase-2-pulse-search-candidate-threshold-regression.md`.
