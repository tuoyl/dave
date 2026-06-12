# Acceptance Record: 2026-06-12 phase-3-bounded-positive-integer-controls

## Scope

- Added a route-layer `parse_bounded_positive_int` helper.
- Tightened upper-bound validation for controls that already have frontend
  limits:
  - `n_bands <= CONFIG.MAX_PLOT_POINTS` for covariance, phase-lag, RMS, and
    RMS-vs-countrate routes.
  - `n_iter <= 100000` for Bootstrap.
- Kept zero and negative values on the existing `positive_integer` contract,
  and over-limit values on `positive_integer_range`.

## Commands

```bash
conda run -n dave-dev python -m py_compile src/main/python/server.py src/main/python/utils/request_validation.py src/test/python/test/api/test_endpoint_contracts.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py -q
conda run -n dave-dev python tools/run_api_contract_checks.py
```

Result:

- Endpoint contracts passed: `728 passed, 2 warnings`.
- API contract runner tests passed: `6 passed`.
- Contract assertions passed: `93 passed`.
- Frontend contracts passed: `52 passed, 2 warnings`.
- API route contracts passed: `47 passed, 12 warnings`.
- Aggregate API contract harness passed.

## Scientific Coverage

- This is a request-contract slice for bounded count controls.
- It prevents oversized energy/count band requests and excessive Bootstrap
  iteration counts from reaching the computational workflows.
- It does not change valid spectrum calculations, valid Bootstrap runs, model
  handling, seed behavior, or response payloads.

## Known Gaps

- Route-side upper bounds are now named in `ROUTE_PARAM_LIMITS`; frontend
  parity remains locked by static frontend contract tests rather than by a
  shared runtime configuration source.
- Other numeric controls with `0` sentinel behavior remain intentionally outside
  this bounded positive integer helper.
