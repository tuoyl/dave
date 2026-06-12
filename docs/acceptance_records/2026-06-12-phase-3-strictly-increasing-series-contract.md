# Phase 3 Acceptance: Strictly Increasing Series Contract

## Scope

This closes another part of the Phaseogram response contract gap by declaring
which numeric coordinate series must remain strictly increasing.

## Change

- Added optional `strictly_increasing_series` support to API response contract
  assertions.
- Declared `get_phaseogram` `phases`, `times`, and `mean_phases` as strictly
  increasing numeric series.
- Added a negative contract test that rejects non-increasing Phaseogram axes.
- Updated endpoint contract metadata checks so strictly increasing series must
  also be declared response series and numeric series.

## Acceptance Criteria

- Phaseogram response contracts fail when declared axes contain repeated or
  decreasing values.
- Contract metadata validation rejects strict-series declarations that are not
  part of the endpoint's declared series and numeric-series payload.
- Existing Phaseogram matrix shape and length-relation response contracts remain
  stable with the stricter axis checks.
- The aggregate API contract harness passes.

## Validation

```bash
conda run -n dave-dev python -m pytest src/test/python/test/api/test_contract_assertions.py::test_series_list_contract_rejects_non_increasing_declared_numeric_series src/test/python/test/api/test_contract_assertions.py::test_series_list_contract_rejects_declared_series_length_relation_drift src/test/python/test/api/test_contract_assertions.py::test_series_list_contract_rejects_declared_matrix_dimension_drift -q
# 3 passed

conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py::test_success_response_contracts_belong_to_declared_endpoints src/test/python/test/api/test_endpoint_contracts.py::test_success_response_contracts_only_declare_kind_supported_keys -q
# 2 passed, 2 warnings

conda run -n dave-dev python -m pytest src/test/python/test/api/test_contract_assertions.py -q
# 98 passed

conda run -n dave-dev python tools/run_api_contract_checks.py
# api-contract-runner-tests: 12 passed
# contract-assertions: 98 passed
# endpoint-contracts: 732 passed, 2 warnings
# frontend-contracts: 55 passed, 2 warnings
# api-route-contracts: 47 passed, 12 warnings
```

## Known Gaps

- Physical units and tolerance semantics are still not validated by the response
  contract layer.
- Other endpoints' frequency and time axes can adopt `strictly_increasing_series`
  after their intended monotonic semantics are confirmed.
