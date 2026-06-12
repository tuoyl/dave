# Phase 2 Acceptance Record: RMF Unmapped Channel Regression

Date: 2026-06-12

## Scope

This slice deepens RMF mapping regression coverage for event channels that are
not present in the RMF `EBOUNDS` table.

## Change

- Added `test_apply_rmf_file_to_dataset_zeros_unmapped_channels` in
  `src/test/python/test/utils/test_dave_engine.py`.
- The test creates a partial RMF fixture with only channels `0..9` and applies
  it to the existing `test.evt` fixture, whose PHA values extend far beyond that
  range.
- The test verifies:
  - the returned channel-energy map contains only the available RMF midpoint
    values;
  - event rows with mapped PHA channels receive `PHA + 0.5`;
  - event rows with unmapped PHA channels receive the legacy `0` energy value;
  - the cached dataset receives an `EVENTS.E` value for every event row.

## Acceptance Criteria

- RMF mapping has direct engine/data-cache regression coverage for partial RMF
  channel maps.
- The existing full-channel RMF mapping regression remains valid.
- The full Phase 2/L4 science regression runner passes.

## Validation

```bash
conda run -n dave-dev python -m py_compile src/test/python/test/utils/test_dave_engine.py
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py::test_apply_rmf_file_to_dataset_zeros_unmapped_channels -q
# 1 passed, 3 warnings

conda run -n dave-dev python tools/run_science_regression_checks.py
# science-runner-tests: 18 passed
# model-regressions: 23 passed, 2 warnings
# utils-regressions: 84 passed, 49 warnings
# science regression checks passed
```

Warnings were the existing optional `numba`, HENDRICS NetCDF fallback, Stingray
time sorting, HENDRICS FITS lightcurve, low-segment RMS, Bootstrap simulation,
cross-spectrum, and phase-lag low-`n_ave` warnings.

## Known Gaps

- RMF mapping now has direct engine coverage for deterministic full-channel
  midpoint mapping, cache invalidation, and partial RMF files with unmapped
  event channels.
