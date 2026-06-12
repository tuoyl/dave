# Phase 3 Acceptance: Sampling Burn-In Relationship Contract

## Scope

This tightens optional Bayesian sampling request validation by enforcing the
relationship between burn-in and total MCMC iterations.

## Change

- Updated `sampling_params` schema validation to parse positive integer values
  once and compare them as a group.
- Rejected `sampling_params.burnin` when it is greater than or equal to
  `sampling_params.niter`.
- Added endpoint contract tests covering both fitting endpoints that accept
  `sampling_params`.
- Preserved existing missing-field, integer-type, and positive-integer
  diagnostics.

## Acceptance Criteria

- Fitting requests with `sampling_params.burnin >= sampling_params.niter` fail
  validation before reaching the fitting engine.
- Existing positive-integer sampling parameter validation still works.
- Existing successful route fixtures remain compatible.
- The aggregate API contract harness passes.

## Validation

```bash
conda run -n dave-dev python -m py_compile src/main/python/utils/request_validation.py src/test/python/test/api/test_endpoint_contracts.py
# passed

conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py::test_json_contracts_reject_sampling_burnin_that_is_not_smaller_than_niter src/test/python/test/api/test_endpoint_contracts.py::test_json_contracts_reject_negative_sampling_param_values -q
# 4 passed, 2 warnings

conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py -q
# 741 passed, 2 warnings

conda run -n dave-dev python tools/run_api_contract_checks.py
# api-contract-runner-tests: 12 passed
# contract-assertions: 104 passed
# endpoint-contracts: 741 passed, 2 warnings
# frontend-contracts: 55 passed, 2 warnings
# api-route-contracts: 47 passed, 12 warnings
```

## Known Gaps

- Frontend upper-bound parity is now covered by
  `2026-06-12-phase-3-sampling-frontend-bounds-contract.md`.
- It does not validate whether the selected sampling settings are scientifically
  sufficient for a specific model or dataset.
