# Phase 3 Acceptance Record: Error Field Type Contracts

Date: 2026-06-11

## Scope

- Tightened shared API error response assertions so every `fields` entry must be a string.
- Tightened optional `expected_type` assertions so declared expected types must be strings.
- Added negative regression tests for non-string error field entries and non-string `expected_type` values.

## Acceptance Commands

```bash
python -m py_compile src/test/python/test/api/contract_assertions.py src/test/python/test/api/test_contract_assertions.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_contract_assertions.py -q
conda run -n dave-dev python tools/run_api_contract_checks.py
git diff --check
```

## Results

- `test_contract_assertions.py`: 24 passed.
- `tools/run_api_contract_checks.py`: passed.
  - Contract assertions: 24 passed.
  - Endpoint contracts: 497 passed, 2 warnings.
  - Frontend contracts: 39 passed, 2 warnings.
  - API route contracts: 47 passed, 12 warnings.

## Notes

- Existing warnings come from optional `numba`/NetCDF availability and Stingray/HENDRICS fixture execution.
- This keeps structured validation errors predictable for frontend field highlighting and user-facing error rendering.
