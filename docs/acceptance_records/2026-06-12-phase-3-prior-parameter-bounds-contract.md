# Acceptance Record: 2026-06-12 phase-3-prior-parameter-bounds-contract

## Scope

- Tightened optional Bayesian prior validation.
- Uniform priors must now satisfy `min <= max`.
- Normal and lognormal priors must now provide a positive `sigma`.
- Preserved existing prior type checks, required-field checks, and numeric
  parsing diagnostics.

## Commands

```bash
conda run -n dave-dev python -m py_compile src/main/python/utils/request_validation.py src/test/python/test/api/test_endpoint_contracts.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py -q
conda run -n dave-dev python tools/run_api_contract_checks.py
```

Result:

- Endpoint contracts passed: `671 passed, 2 warnings`.
- API contract runner tests passed: `6 passed`.
- Contract assertions passed: `93 passed`.
- Frontend contracts passed: `49 passed, 2 warnings`.
- API route contracts passed: `47 passed, 12 warnings`.
- Aggregate API contract harness passed.

## Scientific Coverage

- This is a request-contract slice for optional Bayesian prior inputs used by
  fitting workflows.
- It prevents inverted uniform bounds and non-positive sigma values from
  reaching the fitting layer.
- It does not change model definitions, likelihood construction, sampler
  behavior, or valid prior payload behavior.

## Known Gaps

- Free-parameter prior coverage is now covered by
  `2026-06-12-phase-3-model-prior-coverage-contract.md`.
- Lognormal parameter semantics still mirror the legacy DAVE frontend/backend
  payload shape and need scientific regression coverage before deeper changes.
