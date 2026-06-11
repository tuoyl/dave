# Phase 3 Acceptance Record: Numeric Contract Rejects Bool

Date: 2026-06-12

## Scope

- Tightened the shared finite numeric assertion so booleans no longer satisfy numeric response contracts.
- Applied the same finite numeric helper to fit-result parameter and statistic fields.
- Added regression tests for boolean values in:
  - ordinary numeric series;
  - scalar numeric series;
  - fit-result parameter fields;
  - fit-result statistic fields;
  - RMF energy-channel maps.

## Acceptance Commands

```bash
python -m py_compile src/test/python/test/api/contract_assertions.py src/test/python/test/api/test_contract_assertions.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_contract_assertions.py -q
conda run -n dave-dev python tools/run_api_contract_checks.py
git diff --check
```

## Results

- `test_contract_assertions.py`: 52 passed.
- `tools/run_api_contract_checks.py`: passed.
  - API contract runner tests: 6 passed.
  - Contract assertions: 52 passed.
  - Endpoint contracts: 498 passed, 2 warnings.
  - Frontend contracts: 39 passed, 2 warnings.
  - API route contracts: 47 passed, 12 warnings.

## Notes

- Existing warnings come from optional `numba`/NetCDF availability and Stingray/HENDRICS fixture execution.
- This prevents Python's `bool` subclassing of `Number` from weakening scientific numeric response contracts.
