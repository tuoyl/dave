# Phase 3 Acceptance: Fit Statistics Field Contract

Date: 2026-06-12

## Scope

- Tightened `fit-result` success response assertions for fit statistics maps.
- Rejected unexpected fit statistics fields unless they are explicitly declared by contract metadata.
- Added `optional_statistics_fields` metadata so powerspectrum fit responses can declare optional `sobs`, `sexp`, and `ssd` statistics while still validating them as finite numbers when present.
- Kept Lomb-Scargle fit statistics unchanged because `sobs`, `sexp`, and `ssd` are required for that endpoint.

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
- Direct contract assertion plus endpoint contract tests: 716 passed, 2 warnings.
- Full API contract harness: passed.
  - API contract runner tests: 6 passed.
  - Contract assertions: 63 passed.
  - Endpoint contracts: 653 passed, 2 warnings.
  - Frontend contracts: 40 passed, 2 warnings.
  - API route contracts: 47 passed, 12 warnings.

## Notes

- An initial stricter version revealed that current powerspectrum fit route responses include `sobs`, `sexp`, and `ssd`; the final contract documents them as optional for powerspectrum fits and required for Lomb-Scargle fits.
- Warnings are existing environment/library warnings from missing optional `numba`, HENDRICS pickle fallback, Stingray time sorting, and HENDRICS FITS lightcurve absolute-time handling.
