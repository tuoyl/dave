# Phase 3 Acceptance Record: HDU Map Key Contracts

Date: 2026-06-11

## Scope

- Tightened `hdu-column-schema` success response assertions to require HDU names to be strings.
- Tightened `hdu-header-map` success response assertions to require HDU names and header names to be strings.
- Added negative regression tests for non-string schema HDU names, header HDU names, and header field names.

## Acceptance Commands

```bash
python -m py_compile src/test/python/test/api/contract_assertions.py src/test/python/test/api/test_contract_assertions.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_contract_assertions.py -q
conda run -n dave-dev python tools/run_api_contract_checks.py
git diff --check
```

## Results

- `test_contract_assertions.py`: 22 passed.
- `tools/run_api_contract_checks.py`: passed.
  - Contract assertions: 22 passed.
  - Endpoint contracts: 497 passed, 2 warnings.
  - Frontend contracts: 39 passed, 2 warnings.
  - API route contracts: 47 passed, 12 warnings.

## Notes

- Existing warnings come from optional `numba`/NetCDF availability and Stingray/HENDRICS fixture execution.
- This keeps dataset schema and header response maps stricter for frontend inspection and rendering workflows.
