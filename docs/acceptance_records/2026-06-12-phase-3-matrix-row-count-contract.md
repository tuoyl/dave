# Phase 3 Acceptance Record: Matrix Row Count Contract

Date: 2026-06-12

## Scope

Nested matrix response contracts already validated numeric values and
rectangular matrix shape. This slice adds endpoint-specific row-count metadata
so stable matrix dimensions can be locked by the shared success-response
contract.

## Change

- Added optional `matrix_row_counts` metadata support to
  `src/test/python/test/api/contract_assertions.py`.
- Declared `get_phaseogram.phaseogram` as an 8-row matrix in
  `src/main/python/utils/endpoint_contracts.py`.
- Added `test_series_list_contract_rejects_declared_numeric_matrix_row_count_drift`
  in `src/test/python/test/api/test_contract_assertions.py`.
- Updated endpoint contract meta-tests so `matrix_row_counts`:
  - is allowed for `series-list` contracts;
  - must reference declared series;
  - must reference declared numeric matrix series;
  - must use positive integer counts.
- Updated the earlier nested-series acceptance record so it no longer lists
  rectangularity and declared row counts as open gaps.

## Acceptance Criteria

- Phaseogram matrix row count drift fails the shared success-response contract.
- Contract metadata meta-tests validate `matrix_row_counts` declarations.
- The aggregate Phase 3 API contract harness passes.

## Validation

```bash
conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py::test_success_response_contracts_belong_to_declared_endpoints src/test/python/test/api/test_endpoint_contracts.py::test_success_response_contracts_only_declare_kind_supported_keys -q
# 2 passed, 2 warnings

conda run -n dave-dev python -m pytest src/test/python/test/api/test_contract_assertions.py -q
# 95 passed

conda run -n dave-dev python tools/run_api_contract_checks.py
# api-contract-runner-tests: 12 passed
# contract-assertions: 95 passed
# endpoint-contracts: 732 passed, 2 warnings
# frontend-contracts: 55 passed, 2 warnings
# api-route-contracts: 47 passed, 12 warnings
```

## Known Gaps

- The contract now locks the phaseogram row count, but it does not yet express
  relationships between phase bins, time bins, profile length, and matrix
  columns. Those scientific dimension relationships remain a later contract
  slice.
