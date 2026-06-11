# Phase 3 Acceptance Record: Fit Result Finite Contracts

Date: 2026-06-12

## Scope

- Tightened `fit-result` success response assertions so numeric parameter fields must be finite.
- Tightened `fit-result` success response assertions so statistic fields must be finite.
- Added negative regression tests for infinite fit parameters and `NaN` fit statistics.

## Acceptance Commands

```bash
python -m py_compile src/test/python/test/api/contract_assertions.py src/test/python/test/api/test_contract_assertions.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_contract_assertions.py -q
conda run -n dave-dev python tools/run_api_contract_checks.py
git diff --check
```

## Results

- `test_contract_assertions.py`: 26 passed.
- `tools/run_api_contract_checks.py`: passed.
  - Contract assertions: 26 passed.
  - Endpoint contracts: 497 passed, 2 warnings.
  - Frontend contracts: 39 passed, 2 warnings.
  - API route contracts: 47 passed, 12 warnings.

## Notes

- Existing warnings come from optional `numba`/NetCDF availability and Stingray/HENDRICS fixture execution.
- This keeps fitted model responses JSON-safe and stable for frontend result tables and plot overlays.
