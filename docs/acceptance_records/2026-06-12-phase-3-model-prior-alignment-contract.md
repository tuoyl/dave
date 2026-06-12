# Phase 3 Acceptance: Model Prior Alignment Contract

## Scope

This tightens optional Bayesian fitting request contracts by validating prior
maps against the submitted model list before the fitting engine is called.

## Change

- Added `JSON_CROSS_FIELD_SCHEMAS` for request validations that need full JSON
  payload context instead of a single field value.
- Added `model_prior_alignment` validation for:
  - `get_fit_powerspectrum_result`;
  - `get_fit_lomb_scargle_result`.
- Rejected `priors` lists whose length does not match `models`.
- Rejected prior entries whose parameter names do not belong to the matching
  model.
- Rejected prior entries for parameters listed as `fixed` on the matching
  model.
- Added metadata tests for cross-field request schema declarations.

## Acceptance Criteria

- Non-Bayesian fitting requests that omit `priors` remain valid.
- Fitting requests with Bayesian `priors` fail validation when prior maps cannot
  be aligned to the submitted model list.
- Unknown model-parameter prior names and fixed-parameter priors fail before
  reaching the fitting engine.
- The aggregate API contract harness passes.

## Validation

```bash
conda run -n dave-dev python -m py_compile src/main/python/server.py src/main/python/utils/request_validation.py src/main/python/utils/endpoint_contracts.py src/test/python/test/api/test_endpoint_contracts.py
# passed

conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py::test_json_contracts_reject_prior_lists_that_do_not_match_model_count src/test/python/test/api/test_endpoint_contracts.py::test_json_contracts_reject_priors_for_unknown_model_parameters src/test/python/test/api/test_endpoint_contracts.py::test_json_contracts_reject_priors_for_fixed_model_parameters src/test/python/test/api/test_endpoint_contracts.py::test_json_cross_field_schemas_belong_to_json_contracts -q
# 7 passed, 2 warnings

conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py -q
# 739 passed, 2 warnings

conda run -n dave-dev python tools/run_api_contract_checks.py
# api-contract-runner-tests: 12 passed
# contract-assertions: 104 passed
# endpoint-contracts: 739 passed, 2 warnings
# frontend-contracts: 55 passed, 2 warnings
# api-route-contracts: 47 passed, 12 warnings
```

## Known Gaps

- The contract does not require priors for every free model parameter. It only
  rejects prior maps that cannot align with the submitted model list.
- The contract does not validate scientific suitability of prior bounds for a
  specific dataset.
