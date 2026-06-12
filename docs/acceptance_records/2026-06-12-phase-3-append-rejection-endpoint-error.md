# Phase 3 Append Rejection Endpoint Error

## Scope

- Converted `/append_file_to_dataset` engine-level empty cache-key failures into
  a structured endpoint error.
- Added API coverage for incompatible append inputs:
  - event FITS source;
  - FITS lightcurve `nextfile`.
- Preserved successful append behavior and the engine-level deterministic empty
  string signal covered by Phase 2 tests.

## Commands

```bash
conda run -n dave-dev python -m pytest src/test/python/test/api/test_server.py::test_append_file_to_dataset_returns_cached_dataset_key src/test/python/test/api/test_server.py::test_append_file_to_dataset_reports_incompatible_inputs -q
```

Result:

- Focused append endpoint tests passed.
- API contract aggregate passed.

## Contract Coverage

The append route now follows the structured error response contract when the
scientific engine rejects incompatible datasets instead of returning a 200
response with an empty cache key.

## Known Gaps

- The error is intentionally endpoint-level and generic. More specific mismatch
  diagnostics would require changing the engine boundary to return rejection
  reasons instead of the current empty-string signal.
