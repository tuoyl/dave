# Phase 1 Acceptance Record: Isolated Server Factory

Date: 2026-06-12

## Scope

This slice advances Phase 1 by making `server.create_app()` construct isolated
Flask app instances instead of returning the module-level app.

## Change

- Added `make_flask_app()` and `configure_app()` in `src/main/python/server.py`.
- Updated `create_app()` to:
  - create a new Flask instance;
  - copy the current route table and view functions from the module-level app;
  - apply per-instance testing/config values;
  - register JSON error handlers on the isolated instance.
- Updated `json_response()` to use `current_app.response_class` so error
  responses are emitted by the active app instance.
- Added `register_error_handlers()` and kept the legacy module-level `app` for
  the existing script/Electron startup path.
- Added API tests for isolated factory instances and isolated JSON error
  handling.

## Acceptance Criteria

- `create_app()` returns separate Flask app objects.
- Per-instance config does not mutate `server.app.config`.
- Copied routes on isolated app instances still use the structured request
  validation error contract.
- Existing route behavior remains compatible with the API contract suite.

## Validation

```bash
conda run -n dave-dev python -m pytest src/test/python/test/api/test_server.py::test_create_app_returns_isolated_flask_instances src/test/python/test/api/test_server.py::test_create_app_isolated_instance_registers_routes_and_json_errors -q
# 2 passed, 2 warnings

conda run -n dave-dev python -m py_compile src/main/python/server.py src/test/python/test/api/test_server.py
# passed

conda run -n dave-dev python tools/run_api_contract_checks.py
# api contract checks passed
# api-route-contracts: 49 passed, 12 warnings
```

Aggregate API harness phases also passed:

- `api-contract-runner-tests`: 12 passed
- `contract-assertions`: 104 passed
- `endpoint-contracts`: 761 passed, 2 warnings
- `frontend-contracts`: 58 passed, 2 warnings

Warnings were the existing optional `numba`, HENDRICS NetCDF fallback, Stingray
time sorting, and HENDRICS FITS lightcurve warnings.

## Known Gaps

- The route functions still live in `server.py`; a later Phase 1/3 slice can
  split route registration into a smaller module if that improves testability.
- Successful endpoint responses still mostly come from `DaveEndpoint` legacy
  strings instead of a fully unified Flask response helper.
