# Phase 3 Acceptance Record: Clear Cache JSON Null Contract

Date: 2026-06-12

## Scope

- Added `require_json_null()` for no-argument JSON endpoints.
- Applied JSON null validation to `/clear_cache`.
- Preserved the legacy empty-body `/clear_cache` call while accepting the
  frontend's declared `json-null` payload.
- Added structured rejection for non-null request bodies with
  `expected_json_null`.

## Validation

Commands run:

```bash
/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python -m pytest src/test/python/test/api/test_endpoint_contracts.py::test_require_json_null_accepts_legacy_empty_body src/test/python/test/api/test_endpoint_contracts.py::test_require_json_null_accepts_frontend_json_null_body src/test/python/test/api/test_endpoint_contracts.py::test_require_json_null_rejects_json_objects src/test/python/test/api/test_endpoint_contracts.py::test_require_json_null_rejects_invalid_non_empty_bodies src/test/python/test/api/test_server.py::test_clear_cache_route src/test/python/test/api/test_server.py::test_clear_cache_route_accepts_frontend_json_null_body src/test/python/test/api/test_server.py::test_clear_cache_route_rejects_non_null_json_body -q
/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python -m py_compile src/main/python/server.py src/main/python/utils/request_validation.py src/main/python/utils/endpoint_contracts.py src/test/python/test/api/test_endpoint_contracts.py src/test/python/test/api/test_server.py
/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python -m pytest src/test/python/test/api/test_endpoint_contracts.py::test_request_validation_error_contracts_are_structured -q
/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python tools/run_api_contract_checks.py --python /Users/tuoyouli/anaconda3/envs/dave-dev/bin/python
```

Results:

- Targeted clear-cache/helper tests: `7 passed, 2 warnings`.
- Request validation error contract meta-test: `1 passed, 2 warnings`.
- Python compile check passed.
- API contract harness passed:
  - `15 passed` for API runner tests.
  - `105 passed` for contract assertions.
  - `790 passed, 2 warnings` for endpoint contracts.
  - `59 passed, 2 warnings` for frontend contracts.
  - `52 passed, 14 warnings` for API route contracts.

## Acceptance

- The `clear_cache` frontend contract and backend route behavior now agree on
  JSON null payload semantics.
- Invalid non-null bodies return a structured request validation error instead
  of being silently ignored.
