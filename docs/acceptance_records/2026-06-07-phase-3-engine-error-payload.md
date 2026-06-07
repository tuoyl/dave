# Phase 3 Engine Error Payload Contract Slice

## Context

- Date: 2026-06-07
- Branch: `revive/refactor-foundation`
- Scope: Structured scientific engine error payloads.

## Changes Made

- Added structured metadata to `DaveEngine.common_error`:
  - `code: engine_error`
  - `location: engine`
  - `fields: []`
- Preserved the legacy `error` message field.
- Registered the engine error contract in `endpoint_contracts.py`.
- Added API coverage for an engine-level `/get_plot_data` configuration error.

## Compatibility Impact

Affected workflows:

- Engine-level validation and calculation errors produced by
  `DaveEngine.common_error`.

Behavior changed:

- Engine errors now include structured metadata.
- HTTP status remains 200 for this slice because these errors are returned from
  scientific functions as payload data. Converting them to non-2xx transport
  errors needs workflow-specific migration.

## Tests And Checks

Commands run:

```bash
python -m py_compile src/main/python/utils/dave_engine.py src/main/python/utils/endpoint_contracts.py src/test/python/test/api/test_endpoint_contracts.py src/test/python/test/api/test_server.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py -q
conda run -n dave-dev python -m pytest src/test/python/test/api/test_server.py::test_get_plot_data_reports_engine_configuration_error -q
conda run -n dave-dev python -m pytest src/test/python/test/api -q
conda run -n dave-dev python -m pytest src/test/python -q
```

Results:

- Endpoint contract tests: 33 passed, 2 warnings in 4.38s.
- Targeted engine error API test: 1 passed, 3 warnings in 4.33s.
- API tests: 84 passed, 12 warnings in 10.81s.
- Full Python suite: 125 passed, 16 warnings in 30.53s.

## Residual Risk

- Engine errors still use HTTP 200 transport status. Future slices should
  migrate individual workflows after the frontend handling path is covered.
