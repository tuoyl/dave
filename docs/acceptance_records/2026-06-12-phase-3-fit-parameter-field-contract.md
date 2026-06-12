# Phase 3 Acceptance: Fit Parameter Field Contract

Date: 2026-06-12

## Scope

- Tightened `fit-result` success response assertions for fit parameter rows.
- Required string parameter fields such as `name` to be non-blank.
- Rejected unexpected fit parameter fields unless they are explicitly declared by contract metadata.
- Added `boolean_parameter_fields` metadata and allowed optional `fixed` flags when they are real booleans.
- Applied the metadata to both powerspectrum and Lomb-Scargle fit result contracts.

## Files

- `src/main/python/utils/endpoint_contracts.py`
- `src/test/python/test/api/contract_assertions.py`
- `src/test/python/test/api/test_contract_assertions.py`
- `src/test/python/test/api/test_endpoint_contracts.py`

## Verification

```bash
python -m py_compile src/main/python/utils/endpoint_contracts.py src/test/python/test/api/contract_assertions.py src/test/python/test/api/test_contract_assertions.py src/test/python/test/api/test_endpoint_contracts.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_contract_assertions.py src/test/python/test/api/test_endpoint_contracts.py -q
conda run -n dave-dev python tools/run_api_contract_checks.py
```

## Results

- `py_compile`: passed.
- Direct contract assertion plus endpoint contract tests: 714 passed, 2 warnings.
- Full API contract harness: passed.
  - API contract runner tests: 6 passed.
  - Contract assertions: 61 passed.
  - Endpoint contracts: 653 passed, 2 warnings.
  - Frontend contracts: 40 passed, 2 warnings.
  - API route contracts: 47 passed, 12 warnings.

## Notes

- Current fit result route fixtures continue to return only `index`, `name`, `opt`, and `err` parameter fields. The `fixed` flag is contract-allowed for future compatibility but is optional and must be boolean if present.
- Warnings are existing environment/library warnings from missing optional `numba`, HENDRICS pickle fallback, Stingray time sorting, and HENDRICS FITS lightcurve absolute-time handling.
