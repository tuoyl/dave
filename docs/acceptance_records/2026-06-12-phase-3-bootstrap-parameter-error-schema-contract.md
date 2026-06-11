# Phase 3 Acceptance Record: Bootstrap Parameter Error Schema Contract

Date: 2026-06-12

## Scope

- Tightened the shared `parameter_error_object_series` success response assertion.
- Required bootstrap parameter-error objects to contain exactly `index`, `name`, and `err`.
- Required parameter-error names to contain non-whitespace content.
- Required parameter-error `err` lists to be non-empty numeric lists.
- Added negative regression tests for extra keys, blank names, and empty error lists.

## Acceptance Commands

```bash
python -m py_compile src/test/python/test/api/contract_assertions.py src/test/python/test/api/test_contract_assertions.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_contract_assertions.py -q
conda run -n dave-dev python tools/run_api_contract_checks.py
git diff --check
```

## Results

- `test_contract_assertions.py`: 47 passed.
- `tools/run_api_contract_checks.py`: passed.
  - API contract runner tests: 6 passed.
  - Contract assertions: 47 passed.
  - Endpoint contracts: 498 passed, 2 warnings.
  - Frontend contracts: 39 passed, 2 warnings.
  - API route contracts: 47 passed, 12 warnings.

## Notes

- Existing warnings come from optional `numba`/NetCDF availability and Stingray/HENDRICS fixture execution.
- This closes the earlier Phase 3 gap where bootstrap parameter-error dictionaries still needed a dedicated schema contract.
