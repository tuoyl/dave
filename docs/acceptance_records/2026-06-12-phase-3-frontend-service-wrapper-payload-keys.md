# Phase 3 Acceptance Record: Frontend Service Wrapper Payload Keys

Date: 2026-06-12

## Scope

This slice tightens static frontend/API contract coverage for Service methods
that assemble request objects inside `service.js`.

## Change

- Added `assert_exact_object_fields_are_forwarded` in
  `src/test/python/test/api/test_frontend_contract.py`.
- Updated `test_frontend_service_methods_forward_declared_request_payloads` so
  `query-object` and `json-object-wrapper` Service methods must forward exactly
  the fields declared in `FRONTEND_SERVICE_METHOD_CONTRACTS`.
- The check now fails when a wrapper drops a declared field, renames the
  forwarded value, duplicates a field, or adds an undeclared request key.

## Acceptance Criteria

- `get_dataset_schema`, `get_dataset_header`, `apply_rmf_file_to_dataset`,
  `append_file_to_dataset`, and `request_intermediate_files` preserve exact
  wrapper payload keys.
- The frontend contract harness passes for the stricter wrapper check.

## Validation

```bash
conda run -n dave-dev python -m pytest src/test/python/test/api/test_frontend_contract.py::test_frontend_service_methods_forward_declared_request_payloads -q
# 1 passed, 2 warnings in 9.16s

conda run -n dave-dev python tools/run_api_contract_checks.py
# api-contract-runner-tests: 12 passed in 0.04s
# contract-assertions: 105 passed in 0.30s
# endpoint-contracts: 761 passed, 2 warnings in 28.36s
# frontend-contracts: 58 passed, 2 warnings in 10.31s
# api-route-contracts: 49 passed, 12 warnings in 24.13s
# api contract checks passed
```

## Known Gaps

- Methods that transparently pass a caller-supplied `data` object now have
  runtime Service wrapper coverage for endpoint selection and payload
  forwarding in
  `2026-06-12-phase-3-frontend-service-json-wrapper-runtime.md`.
- Exact scientific payload keys for the caller-supplied `data` objects still
  rely on panel/factory payload contract tests.
