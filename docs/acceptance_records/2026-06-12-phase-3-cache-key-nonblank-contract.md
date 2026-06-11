# Phase 3 Acceptance Record: Cache Key Nonblank Contract

Date: 2026-06-12

## Scope

- Tightened the `cache-key-string` success response assertion used by cached dataset responses.
- Required returned cache keys to contain non-whitespace content.
- Added a negative regression test for blank cache key strings.

## Acceptance Commands

```bash
python -m py_compile src/test/python/test/api/contract_assertions.py src/test/python/test/api/test_contract_assertions.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_contract_assertions.py -q
conda run -n dave-dev python tools/run_api_contract_checks.py
git diff --check
```

## Results

- `test_contract_assertions.py`: 35 passed.
- `tools/run_api_contract_checks.py`: passed.
  - API contract runner tests: 6 passed.
  - Contract assertions: 35 passed.
  - Endpoint contracts: 498 passed, 2 warnings.
  - Frontend contracts: 39 passed, 2 warnings.
  - API route contracts: 47 passed, 12 warnings.

## Notes

- Existing warnings come from optional `numba`/NetCDF availability and Stingray/HENDRICS fixture execution.
- This protects frontend cached-dataset flows from receiving blank cache keys that cannot reliably identify backend cache entries.
