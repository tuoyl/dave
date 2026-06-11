# Phase 3 Acceptance Record: Request Validation Error Payload Normalization

Date: 2026-06-12

## Scope

- Normalized `RequestValidationError` payload fields at the runtime error boundary.
- Trimmed field names and discarded blank field entries.
- Trimmed `expected_type` and omitted it when it is blank.
- Added an endpoint-contract test for the normalized `to_payload()` shape.

## Acceptance Commands

```bash
python -m py_compile src/main/python/utils/request_validation.py src/test/python/test/api/test_endpoint_contracts.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py -q
conda run -n dave-dev python tools/run_api_contract_checks.py
git diff --check
```

## Results

- `test_endpoint_contracts.py`: 499 passed, 2 warnings.
- `tools/run_api_contract_checks.py`: passed.
  - API contract runner tests: 6 passed.
  - Contract assertions: 55 passed.
  - Endpoint contracts: 499 passed, 2 warnings.
  - Frontend contracts: 39 passed, 2 warnings.
  - API route contracts: 47 passed, 12 warnings.

## Notes

- Existing warnings come from optional `numba`/NetCDF availability and Stingray/HENDRICS fixture execution.
- This reinforces the nonblank structured-error contract at the runtime payload source, not only in the shared test assertion.
