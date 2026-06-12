# Phase 3 API Runner Dynamic Compile Discovery

Date: 2026-06-12

## Scope

- Changed `tools/run_api_contract_checks.py` so the `compile-api-contracts`
  phase discovers current `src/test/python/test/api/test_*.py` files
  dynamically.
- Kept stable compile coverage for `endpoint_contracts.py`,
  `contract_assertions.py`, and the runner test module.
- Added runner tests for API test discovery and for the compile phase using the
  discovered compile path list.

## Commands

```bash
conda run -n dave-dev python -m pytest src/test/python/test/tools/test_run_api_contract_checks.py -q
conda run -n dave-dev python tools/run_api_contract_checks.py --list
conda run -n dave-dev python tools/run_api_contract_checks.py
git diff --check
```

## Results

- Runner tests passed: 12 tests.
- The Phase 3 runner listed all current phases.
- The full Phase 3 API contract aggregate passed.
- Aggregate phase results were 12 runner tests, 93 contract assertion tests,
  728 endpoint contract tests, 53 frontend contract tests, and 47 API route
  contract tests.
- Whitespace validation passed.

## Scientific Coverage

- No scientific behavior changed.
- This improves Phase 3 API contract maintenance by making new API contract test
  modules enter the compile phase automatically.

## Known Gaps

- Warnings are existing environment/library warnings from optional `numba`,
  HENDRICS NetCDF fallback, Stingray time sorting, and HENDRICS FITS lightcurve
  handling.
