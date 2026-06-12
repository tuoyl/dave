# Phase 3 Acceptance Record: Optional JSON Value Boundary

Date: 2026-06-12

## Scope

- Added `optional_json_value()` for optional JSON fields.
- Replaced route-local optional field `if` blocks with the shared helper for:
  - `variance_opts`
  - `priors`
  - `sampling_params`
  - `binary_params`
- Added direct helper tests and a route regression test for missing optional fit
  controls.

## Validation

Commands run:

```bash
/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python -m pytest src/test/python/test/api/test_endpoint_contracts.py::test_optional_json_value_returns_present_values_without_copying src/test/python/test/api/test_endpoint_contracts.py::test_optional_json_value_returns_default_for_missing_fields src/test/python/test/api/test_server.py::test_get_fit_powerspectrum_result_passes_missing_optional_values_as_none -q
/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python -m py_compile src/main/python/server.py src/main/python/utils/request_validation.py src/test/python/test/api/test_endpoint_contracts.py src/test/python/test/api/test_server.py
/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python tools/run_api_contract_checks.py --python /Users/tuoyouli/anaconda3/envs/dave-dev/bin/python
```

Results:

- Targeted optional-field tests: `3 passed, 2 warnings`.
- Python compile check passed.
- API contract harness passed:
  - `15 passed` for API runner tests.
  - `105 passed` for contract assertions.
  - `794 passed, 2 warnings` for endpoint contracts.
  - `60 passed, 2 warnings` for frontend contracts.
  - `54 passed, 14 warnings` for API route contracts.

## Acceptance

- Optional JSON field extraction is now centralized at the request validation
  boundary.
- Routes preserve the legacy behavior of forwarding `None` when optional fields
  are absent.
