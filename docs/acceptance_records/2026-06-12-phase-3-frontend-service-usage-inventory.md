# Phase 3 Frontend Service Usage Inventory

Date: 2026-06-12

## Scope

- Added metadata coverage for the expected frontend Service method usage
  inventory.
- Required every expected usage-count entry to name a declared Service method.
- Required every expected usage count to be a positive integer.

## Commands

```bash
conda run -n dave-dev python -m pytest src/test/python/test/api/test_frontend_contract.py -q
conda run -n dave-dev python tools/run_api_contract_checks.py
git diff --check
```

## Results

- Frontend contract tests passed: 55 tests.
- The full Phase 3 API contract aggregate passed.
- Aggregate phase results were 12 runner tests, 93 contract assertion tests,
  731 endpoint contract tests, 55 frontend contract tests, and 47 API route
  contract tests.
- Whitespace validation passed.

## Scientific Coverage

- No scientific behavior changed.
- This strengthens Phase 3 frontend contract maintenance by keeping the Service
  usage inventory tied to declared GUI/server API methods.

## Known Gaps

- Warnings are existing environment/library warnings from optional `numba`,
  HENDRICS NetCDF fallback, Stingray time sorting, and HENDRICS FITS lightcurve
  handling.
