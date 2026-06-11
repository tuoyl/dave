# Phase 3 Acceptance Record: Numeric Request Validation Rejects Bool

Date: 2026-06-12

## Scope

- Tightened runtime numeric request validation so booleans no longer satisfy numeric fields.
- Added shared internal numeric parsing helpers for schema validators and top-level numeric parsing.
- Applied the helpers to numeric list, pair, triple, filter, plot config, model, prior, sampling, light-curve option, and server-config validators.
- Added endpoint-contract tests for boolean top-level numeric fields and nested numeric list, pair, and triple values.

## Acceptance Commands

```bash
python -m py_compile src/main/python/utils/request_validation.py src/test/python/test/api/test_endpoint_contracts.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py -q
conda run -n dave-dev python tools/run_api_contract_checks.py
git diff --check
```

## Results

- `test_endpoint_contracts.py`: 578 passed, 2 warnings.
- `tools/run_api_contract_checks.py`: passed.
  - API contract runner tests: 6 passed.
  - Contract assertions: 55 passed.
  - Endpoint contracts: 578 passed, 2 warnings.
  - Frontend contracts: 39 passed, 2 warnings.
  - API route contracts: 47 passed, 12 warnings.

## Notes

- Existing warnings come from optional `numba`/NetCDF availability and Stingray/HENDRICS fixture execution.
- This prevents Python's `bool` subclassing from weakening scientific numeric request contracts while preserving existing string-number compatibility.
