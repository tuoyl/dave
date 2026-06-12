# Phase 3 Frontend Service Contract Metadata

Date: 2026-06-12

## Scope

- Added explicit supported transport and request-payload kind sets for frontend
  service contract tests.
- Added metadata coverage requiring service method names, transports, payload
  kinds, payload arguments, and payload fields to be nonblank strings.
- Kept existing frontend/server transport and payload forwarding checks
  unchanged.

## Commands

```bash
conda run -n dave-dev python -m pytest src/test/python/test/api/test_frontend_contract.py -q
conda run -n dave-dev python tools/run_api_contract_checks.py
git diff --check
```

## Results

- Frontend contract tests passed: 54 tests.
- The full Phase 3 API contract aggregate passed.
- Aggregate phase results were 12 runner tests, 93 contract assertion tests,
  731 endpoint contract tests, 54 frontend contract tests, and 47 API route
  contract tests.
- Whitespace validation passed.

## Scientific Coverage

- No scientific behavior changed.
- This strengthens Phase 3 GUI/server contract metadata so future frontend
  service declarations cannot introduce blank or unsupported transport and
  payload names.

## Known Gaps

- Warnings are existing environment/library warnings from optional `numba`,
  HENDRICS NetCDF fallback, Stingray time sorting, and HENDRICS FITS lightcurve
  handling.
