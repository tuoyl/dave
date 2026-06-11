# Phase 3 Acceptance Record: Filename List Nonempty Contract

Date: 2026-06-12

## Scope

- Tightened the `filename-list` success response assertion used by upload and intermediate-file responses.
- Required every returned filename string to be non-empty.
- Added a negative regression test for empty filename list entries.

## Acceptance Commands

```bash
python -m py_compile src/test/python/test/api/contract_assertions.py src/test/python/test/api/test_contract_assertions.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_contract_assertions.py -q
conda run -n dave-dev python tools/run_api_contract_checks.py
git diff --check
```

## Results

- `test_contract_assertions.py`: 34 passed.
- `tools/run_api_contract_checks.py`: passed.
  - API contract runner tests: 6 passed.
  - Contract assertions: 34 passed.
  - Endpoint contracts: 498 passed, 2 warnings.
  - Frontend contracts: 39 passed, 2 warnings.
  - API route contracts: 47 passed, 12 warnings.

## Notes

- Existing warnings come from optional `numba`/NetCDF availability and Stingray/HENDRICS fixture execution.
- This protects frontend upload and intermediate-file flows from blank filenames that cannot be displayed or selected reliably.
