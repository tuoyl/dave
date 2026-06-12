# Phase 2 Acceptance Record: Append Rejection Regressions

Date: 2026-06-12

## Scope

This slice adds direct engine-level regression coverage for append-file inputs
that must not produce a derived cached dataset.

## Change

- Added `test_append_file_to_dataset_rejects_event_lightcurve_mismatch`.
- Added `test_append_file_to_dataset_rejects_lightcurve_bin_size_mismatch`.
- The tests cover:
  - appending an event FITS dataset to a FITS lightcurve dataset;
  - appending two FITS lightcurve datasets whose binsizes differ.

## Acceptance Criteria

- Incompatible event/lightcurve append inputs return an empty cache key.
- Lightcurve append inputs with mismatched binsizes return an empty cache key.
- The rejection paths remain covered below the HTTP response contract layer.
- Existing successful append behavior remains covered by the shifted event
  regression.

## Validation

```bash
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py::test_append_file_to_dataset_rejects_event_lightcurve_mismatch src/test/python/test/utils/test_dave_engine.py::test_append_file_to_dataset_rejects_lightcurve_bin_size_mismatch -q
# 2 passed, 5 warnings in 11.96s

conda run -n dave-dev python -m py_compile src/test/python/test/utils/test_dave_engine.py
# passed

conda run -n dave-dev python tools/run_science_regression_checks.py
# runner: 18 passed in 0.12s
# model: 23 passed, 2 warnings in 22.77s
# utils: 122 passed, 113 warnings in 57.48s
# science regression checks passed
```

## Known Gaps

- This slice preserves the engine-level empty-string failure signal. A later
  Phase 3 route contract now exposes incompatible append inputs as structured
  endpoint errors while keeping the engine boundary deterministic.
