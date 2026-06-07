# Phase 3 Request Validation Error Contract Slice

## Context

- Date: 2026-06-07
- Branch: `revive/refactor-foundation`
- Scope: Structured API error payloads for request validation failures.

## Changes Made

- Added `RequestValidationError` for route-level request validation.
- Kept the legacy `error` message field for frontend compatibility.
- Added structured fields for validation failures:
  - `code`
  - `location`
  - `fields`
  - `expected_type` for numeric conversion errors.
- Registered request validation error contracts in `endpoint_contracts.py`.
- Updated API contract tests for missing query parameters and missing JSON
  fields.
- Added explicit coverage for JSON bodies that are present but not objects.

## Compatibility Impact

Affected workflows:

- Missing query parameter errors.
- Missing JSON body errors.
- Non-object JSON body errors.
- Missing JSON field errors.
- Invalid numeric field errors.

Behavior changed:

- These failures still return HTTP 400 and still include the old `error`
  string.
- The payload now includes structured metadata so the frontend can distinguish
  user input errors from other server failures.

## Tests And Checks

Commands run:

```bash
python -m py_compile src/main/python/server.py src/main/python/utils/request_validation.py src/main/python/utils/endpoint_contracts.py src/test/python/test/api/test_endpoint_contracts.py src/test/python/test/api/test_server.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py -q
conda run -n dave-dev python -m pytest src/test/python/test/api/test_server.py::test_get_dataset_schema_requires_filename_query_parameter src/test/python/test/api/test_server.py::test_get_plot_data_requires_json_body src/test/python/test/api/test_server.py::test_get_plot_data_requires_json_object_body src/test/python/test/api/test_server.py::test_get_plot_data_reports_missing_json_fields src/test/python/test/api/test_server.py::test_get_lightcurve_reports_invalid_numeric_field -q
conda run -n dave-dev python -m pytest src/test/python/test/api -q
conda run -n dave-dev python -m pytest src/test/python -q
```

Results:

- Endpoint contract tests: 31 passed, 2 warnings in 4.69s.
- Targeted server validation tests: 5 passed, 2 warnings in 4.63s.
- API tests: 81 passed, 12 warnings in 10.37s.
- Full Python suite: 122 passed, 16 warnings in 30.14s.

## Residual Risk

- Legacy engine and endpoint-layer product errors still often return HTTP 200
  with an `error` field. They need separate migration slices because changing
  those statuses can affect frontend control flow.
