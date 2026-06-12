# Acceptance Record: 2026-06-12 phase-3-positive-sampling-params-contract

## Scope

- Tightened optional Bayesian sampling parameter validation.
- `sampling_params.nwalkers`, `niter`, `burnin`, `threads`, and `nsamples`
  must now be positive integers.
- Preserved existing integer parsing and missing-field diagnostics.
- Kept the contract aligned with the frontend fitting panel controls, which
  define a minimum value of `1` for the same sampling parameters.

## Commands

```bash
conda run -n dave-dev python -m py_compile src/main/python/utils/request_validation.py src/test/python/test/api/test_endpoint_contracts.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py -q
conda run -n dave-dev python tools/run_api_contract_checks.py
```

Result:

- Endpoint contracts passed: `665 passed, 2 warnings`.
- API contract runner tests passed: `6 passed`.
- Contract assertions passed: `93 passed`.
- Frontend contracts passed: `49 passed, 2 warnings`.
- API route contracts passed: `47 passed, 12 warnings`.
- Aggregate API contract harness passed.

## Scientific Coverage

- This is a request-contract slice for optional MCMC sampling inputs used by
  fitting workflows.
- It prevents zero or negative sampling settings from reaching the fitting
  layer.
- It does not change maximum-likelihood fitting, posterior construction,
  sampler implementation, or valid positive sampling payload behavior.

## Known Gaps

- Burn-in versus iteration-count relationship validation is now covered by
  `2026-06-12-phase-3-sampling-burnin-relationship-contract.md`.
- Frontend upper-bound parity is now covered by
  `2026-06-12-phase-3-sampling-frontend-bounds-contract.md`.
