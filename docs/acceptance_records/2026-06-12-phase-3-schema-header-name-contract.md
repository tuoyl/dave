# Phase 3 Acceptance: Schema And Header Name Contract

Date: 2026-06-12

## Scope

- Tightened `hdu-column-schema` success response assertions so HDU names, column names, and schema header metadata names must be non-blank strings.
- Tightened `hdu-header-map` success response assertions so HDU names and header names must be non-blank strings.
- Added direct negative contract tests for blank HDU names, column names, and header names.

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
- Direct contract assertion tests: 70 passed.
- Full API contract harness: passed.
  - API contract runner tests: 6 passed.
  - Contract assertions: 70 passed.
  - Endpoint contracts: 653 passed, 2 warnings.
  - Frontend contracts: 40 passed, 2 warnings.
  - API route contracts: 47 passed, 12 warnings.

## Notes

- Current dataset schema and header route fixtures already use non-blank names.
- Warnings are existing environment/library warnings from missing optional `numba`, HENDRICS pickle fallback, Stingray time sorting, and HENDRICS FITS lightcurve absolute-time handling.
