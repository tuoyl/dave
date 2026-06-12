# Phase 3 Acceptance: Sampling Frontend Bounds Contract

## Scope

This aligns backend Bayesian sampling request validation with the frontend
sampling controls and fixes the default burn-in value so the default Bayesian
payload satisfies backend relationship validation.

## Change

- Added `SAMPLING_PARAM_LIMITS` in request validation:
  - `nwalkers <= 2500`;
  - `niter <= 500`;
  - `burnin <= 500`;
  - `threads <= 100`;
  - `nsamples <= 5000`.
- Reused schema-level `positive_integer_range` diagnostics for over-limit
  sampling values.
- Changed the frontend fitting panel default `burnin` from `50` to `25` so it
  is smaller than the default `niter` of `50`.
- Added endpoint contract tests for every sampling parameter upper bound on
  both fitting endpoints.
- Added a frontend contract test that parses `fitTabpanel.js` and verifies
  sampling defaults are inside their min/max bounds and `burnin < niter`.

## Acceptance Criteria

- Sampling parameters above the frontend control maxima fail backend request
  validation before reaching the fitting engine.
- Frontend sampling defaults remain inside their declared bounds.
- Frontend default `burnin` remains smaller than default `niter`.
- The aggregate API contract harness passes.

## Validation

```bash
conda run -n dave-dev python -m py_compile src/main/python/utils/request_validation.py src/test/python/test/api/test_endpoint_contracts.py src/test/python/test/api/test_frontend_contract.py
# passed

conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py::test_json_contracts_reject_sampling_param_values_above_frontend_bounds src/test/python/test/api/test_endpoint_contracts.py::test_json_contracts_reject_sampling_burnin_that_is_not_smaller_than_niter src/test/python/test/api/test_frontend_contract.py::test_fit_panel_sampling_defaults_match_backend_relationship_contracts -q
# 13 passed, 2 warnings

conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py src/test/python/test/api/test_frontend_contract.py -q
# 807 passed, 2 warnings

conda run -n dave-dev python tools/run_api_contract_checks.py
# api-contract-runner-tests: 12 passed
# contract-assertions: 104 passed
# endpoint-contracts: 751 passed, 2 warnings
# frontend-contracts: 56 passed, 2 warnings
# api-route-contracts: 47 passed, 12 warnings
```

## Known Gaps

- Sampling settings are bounded against frontend controls, but the contract does
  not validate whether a selected MCMC configuration is scientifically
  sufficient for a specific model or dataset.
