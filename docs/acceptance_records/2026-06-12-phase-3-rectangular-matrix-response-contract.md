# Phase 3 Acceptance: Rectangular Matrix Response Contract

Date: 2026-06-12

## Scope

- Added `rectangular_numeric_matrix_series` success-response metadata for matrix series that must be rectangular.
- Applied the stricter rectangular matrix contract to `get_phaseogram.phaseogram`.
- Kept the existing `numeric_matrix_series` behavior for compatibility with current cross-spectrum payloads, where a second matrix row can be an empty error row.
- Added direct negative contract tests for empty matrix rows and ragged matrix values.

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
- Direct contract assertion plus endpoint contract tests: 710 passed, 2 warnings.
- Full API contract harness: passed.
  - API contract runner tests: 6 passed.
  - Contract assertions: 57 passed.
  - Endpoint contracts: 653 passed, 2 warnings.
  - Frontend contracts: 40 passed, 2 warnings.
  - API route contracts: 47 passed, 12 warnings.

## Notes

- An initial version made all numeric matrix series rectangular and correctly failed on the current cross-spectrum route fixture. The final contract is narrower: only series declared in `rectangular_numeric_matrix_series` get rectangularity checks.
- Warnings are existing environment/library warnings from missing optional `numba`, HENDRICS pickle fallback, Stingray time sorting, and HENDRICS FITS lightcurve absolute-time handling.
