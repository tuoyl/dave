# Phase 3 Acceptance Record: Phaseogram Dimension Contract

Date: 2026-06-12

## Scope

The Phaseogram response contract already checked matrix numeric values,
rectangularity, and row count. This slice adds cross-series dimension
relationships so the shared success-response contract can detect drift between
the phaseogram matrix and its phase/time/profile companion series.

## Change

- Added optional `series_length_relations` support to
  `src/test/python/test/api/contract_assertions.py`.
- Added optional `matrix_dimensions` support to
  `src/test/python/test/api/contract_assertions.py`.
- Declared the current `get_phaseogram` dimension relationships in
  `src/main/python/utils/endpoint_contracts.py`:
  - `mean_phases` length equals `phases` length minus one;
  - `profile` length equals `times` length minus one;
  - `phaseogram` matrix rows match `profile` length;
  - `phaseogram` matrix columns match `mean_phases` length.
- Added direct negative contract tests for:
  - declared companion-series length drift;
  - declared matrix column drift.
- Updated endpoint contract meta-tests so the new metadata references declared
  series and rectangular numeric matrix series.
- Updated the previous matrix-row-count acceptance record so it points to this
  closure instead of leaving Phaseogram dimension relationships open.

## Acceptance Criteria

- Phaseogram response contracts fail when companion series lengths drift.
- Phaseogram response contracts fail when matrix columns no longer match
  `mean_phases`.
- Metadata meta-tests validate `series_length_relations` and
  `matrix_dimensions` declarations.
- The aggregate Phase 3 API contract harness passes.

## Validation

```bash
conda run -n dave-dev python -m pytest src/test/python/test/api/test_contract_assertions.py::test_series_list_contract_rejects_declared_series_length_relation_drift src/test/python/test/api/test_contract_assertions.py::test_series_list_contract_rejects_declared_matrix_dimension_drift src/test/python/test/api/test_contract_assertions.py::test_series_list_contract_rejects_declared_numeric_matrix_row_count_drift -q
# 3 passed

conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py::test_success_response_contracts_belong_to_declared_endpoints src/test/python/test/api/test_endpoint_contracts.py::test_success_response_contracts_only_declare_kind_supported_keys -q
# 2 passed, 2 warnings

conda run -n dave-dev python -m pytest src/test/python/test/api/test_contract_assertions.py -q
# 97 passed

conda run -n dave-dev python tools/run_api_contract_checks.py
# api-contract-runner-tests: 12 passed
# contract-assertions: 97 passed
# endpoint-contracts: 732 passed, 2 warnings
# frontend-contracts: 55 passed, 2 warnings
# api-route-contracts: 47 passed, 12 warnings
```

## Known Gaps

- The contract now locks the current Phaseogram dimension relationships, but it
  does not yet validate numerical monotonicity, physical units, or tolerances of
  the phase/time axes.
