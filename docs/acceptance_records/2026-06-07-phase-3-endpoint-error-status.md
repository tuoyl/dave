# Phase 3 Endpoint Error Status Contract Slice

## Context

- Date: 2026-06-07
- Branch: `revive/refactor-foundation`
- Scope: Structured endpoint-layer product errors.

## Changes Made

- Changed `DaveEndpoint.common_error` from a plain JSON string response to a
  Flask-compatible HTTP 400 response tuple.
- Kept the legacy `error` message field.
- Added structured metadata for endpoint-layer errors:
  - `code: endpoint_error`
  - `location: endpoint`
  - `fields: []`
- Registered the endpoint error contract in `endpoint_contracts.py`.
- Updated invalid-file API tests to assert HTTP 400 and the structured payload.

## Compatibility Impact

Affected workflows:

- Invalid source file or cache-key handling in endpoint-layer routes.
- Upload and append/RMF endpoint errors that already pass through
  `DaveEndpoint.common_error`.

Behavior changed:

- Endpoint-layer product errors now return HTTP 400 instead of HTTP 200.
- The old `error` string remains intact so legacy frontend messages can still
  display the same text.

## Tests And Checks

Commands run:

```bash
python -m py_compile src/main/python/utils/dave_endpoint.py src/main/python/utils/endpoint_contracts.py src/test/python/test/api/test_endpoint_contracts.py src/test/python/test/api/test_server.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py -q
conda run -n dave-dev python -m pytest src/test/python/test/api/test_server.py::test_get_dataset_schema_reports_invalid_file src/test/python/test/api/test_server.py::test_get_dataset_header_reports_invalid_file src/test/python/test/api/test_server.py::test_get_plot_data_reports_invalid_source_file src/test/python/test/api/test_server.py::test_get_lightcurve_reports_invalid_source_file src/test/python/test/api/test_server.py::test_get_power_density_spectrum_reports_invalid_source_file src/test/python/test/api/test_server.py::test_get_dynamical_spectrum_reports_invalid_source_file src/test/python/test/api/test_server.py::test_get_cross_spectrum_reports_invalid_source_file_1 src/test/python/test/api/test_server.py::test_get_cross_spectrum_reports_invalid_source_file_2 -q
conda run -n dave-dev python -m pytest src/test/python/test/api -q
conda run -n dave-dev python -m pytest src/test/python -q
```

Results:

- Endpoint contract tests: 32 passed, 2 warnings in 3.81s.
- Targeted endpoint error tests: 8 passed, 2 warnings in 3.89s.
- API tests: 82 passed, 12 warnings in 18.83s.
- Full Python suite: 123 passed, 16 warnings in 89.04s.

## Residual Risk

- Scientific engine errors can still be embedded in successful HTTP responses
  because they are produced below the endpoint layer. Migrating those needs
  separate workflow-specific slices to avoid changing algorithm behavior and
  transport behavior at the same time.
