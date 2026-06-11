# Phase 3 Acceptance Record: Nested String Schema Nonblank Validation

Date: 2026-06-12

## Scope

- Tightened runtime validation for nested string identifiers in JSON request schemas.
- Required non-whitespace strings for:
  - axis table and column names;
  - filter table, column, and optional source labels;
  - bulk plot config ids and classes;
  - plot style types;
  - model types and fixed parameter names;
  - prior types;
  - server configuration string values.
- Added endpoint-contract tests for whitespace-only values across these schema paths.

## Acceptance Commands

```bash
python -m py_compile src/main/python/utils/request_validation.py src/test/python/test/api/test_endpoint_contracts.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py -q
conda run -n dave-dev python tools/run_api_contract_checks.py
git diff --check
```

## Results

- `test_endpoint_contracts.py`: 644 passed, 2 warnings.
- `tools/run_api_contract_checks.py`: passed.
  - API contract runner tests: 6 passed.
  - Contract assertions: 55 passed.
  - Endpoint contracts: 644 passed, 2 warnings.
  - Frontend contracts: 39 passed, 2 warnings.
  - API route contracts: 47 passed, 12 warnings.

## Notes

- Existing warnings come from optional `numba`/NetCDF availability and Stingray/HENDRICS fixture execution.
- This prevents whitespace-only request identifiers from reaching endpoint and engine code while preserving existing nonblank string compatibility.
