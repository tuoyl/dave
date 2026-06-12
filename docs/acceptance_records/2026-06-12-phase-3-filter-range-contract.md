# Acceptance Record: 2026-06-12 phase-3-filter-range-contract

## Scope

- Tightened `filter_list` request validation.
- Filter items now reject inverted numeric ranges where `from > to`.
- Equal bounds remain valid for zero-width or single-value selections.
- Existing filter object, string, optional string, and numeric parsing
  diagnostics are preserved.

## Commands

```bash
conda run -n dave-dev python -m py_compile src/main/python/utils/request_validation.py src/test/python/test/api/test_endpoint_contracts.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py -q
conda run -n dave-dev python tools/run_api_contract_checks.py
```

Result:

- Endpoint contracts passed: `693 passed, 2 warnings`.
- API contract runner tests passed: `6 passed`.
- Contract assertions passed: `93 passed`.
- Frontend contracts passed: `49 passed, 2 warnings`.
- API route contracts passed: `47 passed, 12 warnings`.
- Aggregate API contract harness passed.

## Scientific Coverage

- This is a request-contract slice for GUI/server filter payloads used across
  plotting, light curves, spectra, fitting, pulse search, and phaseogram
  endpoints.
- It prevents inverted selection windows from reaching filtering and scientific
  workflow code.
- It does not change valid filter behavior or any scientific algorithm.

## Known Gaps

- This contract does not validate whether a filter's table/column names exist
  in a specific dataset. That remains dataset-schema-aware validation work.
