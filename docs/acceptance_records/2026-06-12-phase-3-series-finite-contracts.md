# Phase 3 Acceptance Record: Series Finite Contracts

Date: 2026-06-12

## Scope

- Tightened `series-list` success response assertions so declared scalar numeric values must be finite.
- Tightened declared numeric series, numeric matrices, numeric value objects, parameter-error objects, and numeric `error_values` so they reject `NaN` and infinite values.
- Added negative regression tests for every affected numeric series shape.

## Acceptance Commands

```bash
python -m py_compile src/test/python/test/api/contract_assertions.py src/test/python/test/api/test_contract_assertions.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_contract_assertions.py -q
conda run -n dave-dev python tools/run_api_contract_checks.py
git diff --check
```

## Results

- `test_contract_assertions.py`: 32 passed.
- `tools/run_api_contract_checks.py`: passed.
  - Contract assertions: 32 passed.
  - Endpoint contracts: 497 passed, 2 warnings.
  - Frontend contracts: 39 passed, 2 warnings.
  - API route contracts: 47 passed, 12 warnings.

## Notes

- Existing warnings come from optional `numba`/NetCDF availability and Stingray/HENDRICS fixture execution.
- This keeps numeric API series stable for frontend plotting, table rendering, and downstream scientific workflow comparisons.
