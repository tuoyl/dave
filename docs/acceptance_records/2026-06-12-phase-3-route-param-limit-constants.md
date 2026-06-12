# Acceptance Record: 2026-06-12 phase-3-route-param-limit-constants

## Scope

- Centralized route-layer numeric upper bounds behind named constants.
- Removed duplicated literal route limits from `server.py` and endpoint
  contract test case generation.
- Preserved the existing frontend static contracts as the guard for parity with
  JavaScript controls.

## Change

- Added `ROUTE_PARAM_LIMITS` to `utils.request_validation`.
- Replaced inline route limit literals for:
  - Bootstrap `n_iter`;
  - Lomb-Scargle `nyquist_factor` and `samples_per_peak`;
  - Pulse Search `segment_size`;
  - Phaseogram `nph` and `nt`.
- Updated endpoint contract tests to derive over-limit cases from the named
  route limit constants.

## Commands

```bash
conda run -n dave-dev python -m py_compile src/main/python/server.py src/main/python/utils/request_validation.py src/test/python/test/api/test_endpoint_contracts.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py::test_route_contracts_reject_over_max_positive_integer_controls src/test/python/test/api/test_endpoint_contracts.py::test_route_contracts_reject_over_max_positive_float_controls src/test/python/test/api/test_endpoint_contracts.py::test_json_contracts_reject_sampling_param_values_above_frontend_bounds -q
conda run -n dave-dev python tools/run_api_contract_checks.py
```

Result:

- Focused endpoint contracts passed: `22 passed, 2 warnings`.
- API contract runner tests passed: `12 passed`.
- Contract assertions passed: `104 passed`.
- Endpoint contracts passed: `758 passed, 2 warnings`.
- Frontend contracts passed: `58 passed, 2 warnings`.
- API route contracts passed: `47 passed, 12 warnings`.
- Aggregate API contract harness passed.

## Scientific Coverage

- This is a maintainability refactor for request validation limits.
- It does not change accepted valid values, rejected invalid values,
  scientific algorithms, or response payloads.

## Known Gaps

- Frontend controls still define their bounds in JavaScript; parity is locked by
  static frontend contract tests rather than by a shared runtime configuration
  source.
- Dataset-dependent suitability checks remain outside route-layer numeric
  bounds.
