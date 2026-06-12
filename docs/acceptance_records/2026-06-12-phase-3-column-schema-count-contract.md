# Phase 3 Acceptance: Column Schema Count Contract

Date: 2026-06-12

## Scope

- Tightened `hdu-column-schema` success response assertions so data-column `count` values must be non-negative integers.
- Kept `min_value` and `max_value` as finite numeric values.
- Added direct negative contract tests for non-integer and negative counts.

## Files

- `src/test/python/test/api/contract_assertions.py`
- `src/test/python/test/api/test_contract_assertions.py`

## Verification

```bash
python -m py_compile src/test/python/test/api/contract_assertions.py src/test/python/test/api/test_contract_assertions.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_contract_assertions.py -q
conda run -n dave-dev python tools/run_api_contract_checks.py
```

## Results

- `py_compile`: passed.
- Direct contract assertion tests: 73 passed.
- Full API contract harness: passed.
  - API contract runner tests: 6 passed.
  - Contract assertions: 73 passed.
  - Endpoint contracts: 653 passed, 2 warnings.
  - Frontend contracts: 40 passed, 2 warnings.
  - API route contracts: 47 passed, 12 warnings.

## Notes

- Current dataset schema route fixtures already use non-negative integer counts generated from `len(...)`.
- Warnings are existing environment/library warnings from missing optional `numba`, HENDRICS pickle fallback, Stingray time sorting, and HENDRICS FITS lightcurve absolute-time handling.
