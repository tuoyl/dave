# Phase 2 Acceptance Record: RMF Engine Mapping Regression

Date: 2026-06-12

## Scope

The scientific workflow inventory identified RMF mapping as mostly protected by
API-route contract coverage. This slice adds a direct L4 engine regression for
the channel-to-energy mapping performed by `DaveEngine.apply_rmf_file_to_dataset`.

## Change

- Added `test_apply_rmf_file_to_dataset_maps_channels_to_event_energy` in
  `src/test/python/test/utils/test_dave_engine.py`.
- The test creates a minimal RMF FITS file with an `EBOUNDS` extension and
  deterministic channels where `E_MIN = channel` and `E_MAX = channel + 1`.
- The test verifies:
  - returned channel energy bins are the midpoint values, including first and
    last representative bins;
  - the cached event dataset receives an `EVENTS.E` column;
  - each event energy equals `PHA + 0.5`;
  - stale `FILTERED_*` and `LC_*` derived cache entries are invalidated.
- Updated `SCIENCE_WORKFLOW_COVERAGE` so RMF mapping now references the engine
  regression test in addition to API route coverage.

## Acceptance Criteria

- RMF mapping has direct engine/data-cache regression coverage.
- The workflow coverage inventory reflects the deeper RMF coverage.
- The full Phase 2/L4 science regression runner passes.

## Validation

```bash
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py::test_apply_rmf_file_to_dataset_maps_channels_to_event_energy -q
# 1 passed, 3 warnings

conda run -n dave-dev python -m pytest src/test/python/test/tools/test_run_science_regression_checks.py -q
# 18 passed

conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py -q
# 6 passed, 6 warnings

conda run -n dave-dev python tools/run_science_regression_checks.py --list-workflows
# RMF mapping now lists src/test/python/test/utils/test_dave_engine.py and src/test/python/test/api/test_server.py

conda run -n dave-dev python tools/run_science_regression_checks.py
# science-runner-tests: 18 passed
# model-regressions: 23 passed, 2 warnings
# utils-regressions: 51 passed, 8 warnings
```

Warnings were the existing optional `numba`, HENDRICS NetCDF fallback, Stingray
time sorting, and HENDRICS FITS lightcurve warnings.

## Known Gaps

- RMF mapping coverage now checks deterministic channel midpoint mapping and
  cache invalidation.
- Partial RMF files with unmapped event channels are now covered by
  `2026-06-12-phase-2-rmf-unmapped-channel-regression.md`.
- End-to-end RMF-enriched covariance, lag-energy, RMS, and RMS-vs-countrate
  workflow regressions are covered by their dedicated Phase 2 engine records.
