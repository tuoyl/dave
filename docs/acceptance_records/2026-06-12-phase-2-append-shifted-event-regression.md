# Phase 2 Acceptance Record: Append Shifted Event Regression

Date: 2026-06-12

## Scope

This slice adds direct engine-level regression coverage for appending a distinct
event FITS file with a later time range.

## Change

- Added `write_time_shifted_event_file` in
  `src/test/python/test/utils/test_dave_engine.py`.
- Added `test_append_file_to_dataset_joins_shifted_event_file`.
- The test creates a temporary copy of `test.evt` shifted by 2048 seconds, calls
  `DaveEngine.append_file_to_dataset`, then reads the returned cache key back
  through `DaveReader.get_file_dataset`.
- The test verifies:
  - the returned cache key is registered in `DsCache`;
  - the cached dataset contains `EVENTS` and `GTI` tables;
  - joined event and PHA arrays have the expected lengths;
  - representative first and last event times preserve the appended offset;
  - the two joined GTI intervals preserve source and shifted-next ranges.

## Acceptance Criteria

- Append-file behavior is covered below the HTTP response contract layer.
- Appending a distinct later event file preserves event times and GTIs in the
  cached derived dataset.
- Existing API append-file contract coverage remains valid.

## Validation

```bash
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py::test_append_file_to_dataset_joins_shifted_event_file -q
# 1 passed, 3 warnings in 9.55s

conda run -n dave-dev python -m py_compile src/main/python/utils/dataset_helper.py src/test/python/test/utils/test_dave_engine.py
# passed

conda run -n dave-dev python tools/run_science_regression_checks.py
# runner: 18 passed in 0.09s
# model: 23 passed, 2 warnings in 17.16s
# utils: 120 passed, 110 warnings in 54.22s
# science regression checks passed
```

## Known Gaps

- Incompatible types and lightcurve bin-size mismatch paths are covered by
  `2026-06-12-phase-2-append-rejection-regressions.md`.
