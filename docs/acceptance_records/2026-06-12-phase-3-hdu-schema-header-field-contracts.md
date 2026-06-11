# Phase 3 Acceptance Record: HDU Schema And Header Field Contracts

Date: 2026-06-12

## Scope

- Tightened the `hdu-column-schema` success response assertion.
- Required real column schemas to declare `id`, `count`, `min_value`, and `max_value`.
- Required column `id` values to be strings and column statistics to be finite numeric values.
- Preserved `HEADER` and `HEADER_COMMENTS` metadata maps as schema-level objects.
- Tightened the `hdu-header-map` assertion by requiring header values to be strings.
- Added negative regression tests for malformed column schema fields and header values.

## Acceptance Commands

```bash
python -m py_compile src/test/python/test/api/contract_assertions.py src/test/python/test/api/test_contract_assertions.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_contract_assertions.py -q
conda run -n dave-dev python tools/run_api_contract_checks.py
git diff --check
```

## Results

- `test_contract_assertions.py`: 43 passed.
- `tools/run_api_contract_checks.py`: passed.
  - API contract runner tests: 6 passed.
  - Contract assertions: 43 passed.
  - Endpoint contracts: 498 passed, 2 warnings.
  - Frontend contracts: 39 passed, 2 warnings.
  - API route contracts: 47 passed, 12 warnings.

## Notes

- Existing warnings come from optional `numba`/NetCDF availability and Stingray/HENDRICS fixture execution.
- This protects the dataset inspection UI from schema payloads that omit basic column statistics or return non-string FITS header values.
