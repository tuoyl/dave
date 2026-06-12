# Acceptance Record: 2026-06-12 phase-3-model-prior-coverage-contract

## Scope

- Tightened optional Bayesian fitting prior alignment.
- A submitted `priors` payload must now provide a prior for every non-fixed
  model parameter.
- Omitted `priors` remain valid for non-Bayesian fitting requests.

## Change

- Extended `model_prior_alignment` validation to compare each model's free
  parameters against the submitted prior map.
- Rejected prior maps that omit any free parameter on the matching model.
- Preserved existing rejection for:
  - prior-list length mismatches;
  - prior names that are not model parameters;
  - prior entries for fixed model parameters.

## Commands

```bash
conda run -n dave-dev python -m py_compile src/main/python/utils/request_validation.py src/test/python/test/api/test_endpoint_contracts.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py::test_json_contracts_reject_prior_lists_that_do_not_match_model_count src/test/python/test/api/test_endpoint_contracts.py::test_json_contracts_reject_priors_for_unknown_model_parameters src/test/python/test/api/test_endpoint_contracts.py::test_json_contracts_reject_priors_for_fixed_model_parameters src/test/python/test/api/test_endpoint_contracts.py::test_json_contracts_reject_priors_that_do_not_cover_free_model_parameters -q
conda run -n dave-dev python tools/run_api_contract_checks.py
```

Result:

- Focused prior-alignment contracts passed: `8 passed, 2 warnings`.
- API contract runner tests passed: `12 passed`.
- Contract assertions passed: `104 passed`.
- Endpoint contracts passed: `760 passed, 2 warnings`.
- Frontend contracts passed: `58 passed, 2 warnings`.
- API route contracts passed: `47 passed, 12 warnings`.
- Aggregate API contract harness passed.

## Scientific Coverage

- This is a request-contract slice for optional Bayesian fitting inputs.
- It prevents partially specified Bayesian prior payloads from reaching the
  fitting workflow.
- It does not change non-Bayesian fitting, valid full-prior Bayesian requests,
  sampler settings, prior numeric semantics, model definitions, or response
  payloads.

## Known Gaps

- The contract still does not validate scientific suitability of prior bounds
  for a specific dataset or model.
- Lognormal parameter semantics still mirror the legacy DAVE frontend/backend
  payload shape and need scientific regression coverage before deeper changes.
