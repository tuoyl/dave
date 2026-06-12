# Phase 3 Request Contract Name Metadata

Date: 2026-06-12

## Scope

- Added endpoint contract metadata coverage for request contract endpoint names,
  field names, numeric expected-type names, JSON field type names, and JSON
  schema names.
- Required all request contract names to be nonblank strings.
- Included no-request-field endpoints in the same endpoint-name metadata check.

## Commands

```bash
conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py -q
conda run -n dave-dev python tools/run_api_contract_checks.py
git diff --check
```

## Results

- Endpoint contract tests passed: 732 tests.
- The full Phase 3 API contract aggregate passed.
- Aggregate phase results were 12 runner tests, 93 contract assertion tests,
  732 endpoint contract tests, 55 frontend contract tests, and 47 API route
  contract tests.
- Whitespace validation passed.

## Scientific Coverage

- No scientific behavior changed.
- This strengthens Phase 3 request metadata so future request contract edits
  cannot introduce blank endpoint, field, type, or schema names.

## Known Gaps

- Warnings are existing environment/library warnings from optional `numba`,
  HENDRICS NetCDF fallback, Stingray time sorting, and HENDRICS FITS lightcurve
  handling.
