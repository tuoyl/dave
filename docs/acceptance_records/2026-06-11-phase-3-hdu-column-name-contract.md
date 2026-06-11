# Phase 3 Acceptance Record: HDU Column Name Contract

Date: 2026-06-11

## Scope

- Tightened the `hdu-column-schema` success response assertion for `get_dataset_schema`.
- Required every returned column name inside each HDU column map to be a string.
- Added a negative regression test that rejects a schema payload containing a non-string column key.

## Acceptance Commands

```bash
python -m py_compile src/test/python/test/api/contract_assertions.py src/test/python/test/api/test_contract_assertions.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_contract_assertions.py -q
conda run -n dave-dev python tools/run_api_contract_checks.py
git diff --check
```

## Results

- `test_contract_assertions.py`: 19 passed.
- `tools/run_api_contract_checks.py`: passed.
  - Contract assertions: 19 passed.
  - Endpoint contracts: 497 passed, 2 warnings.
  - Frontend contracts: 39 passed, 2 warnings.
  - API route contracts: 47 passed, 12 warnings.

## Notes

- The warnings are existing optional dependency and FITS/time sorting warnings from Stingray/HENDRICS test execution.
- This keeps Phase 3 API contract checks stricter around schema metadata that the frontend depends on for dataset exploration.
