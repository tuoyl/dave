# Phase 3 Acceptance: Non-Rectangular Matrix Row Dimension Contract

## Scope

This closes the response-contract gap for matrix-like series whose rows have
different allowed shapes. The current cross-spectrum lag and coherence payloads
contain a value row plus an optional error row that may be empty.

## Change

- Added `matrix_row_dimensions` success-response metadata for numeric matrix
  series that need row-specific length checks without requiring full
  rectangularity.
- Declared `get_cross_spectrum.time_lag` and `get_cross_spectrum.coherence` as
  two-row matrices.
- Declared both cross-spectrum matrix rows as tied to the `frequency` axis while
  allowing row `1` to remain empty for current empty-error payloads.
- Added direct contract tests for:
  - accepted optional empty matrix error rows;
  - rejected cross-spectrum matrix row-count drift;
  - rejected cross-spectrum matrix row dimension drift.
- Extended endpoint metadata meta-tests for the new row-dimension metadata.

## Acceptance Criteria

- Cross-spectrum `time_lag` and `coherence` responses fail contract validation
  when their row count changes.
- Non-empty cross-spectrum matrix rows fail contract validation when their
  column count no longer matches `frequency`.
- Empty optional error rows remain compatible with the current route fixtures.
- The aggregate API contract harness passes.

## Validation

```bash
conda run -n dave-dev python -m pytest src/test/python/test/api/test_contract_assertions.py::test_series_list_contract_allows_declared_optional_empty_matrix_dimension_row src/test/python/test/api/test_contract_assertions.py::test_series_list_contract_rejects_declared_numeric_matrix_row_count_drift_for_cross_spectrum src/test/python/test/api/test_contract_assertions.py::test_series_list_contract_rejects_declared_numeric_matrix_row_dimension_drift -q
# 3 passed

conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py::test_success_response_contracts_belong_to_declared_endpoints src/test/python/test/api/test_endpoint_contracts.py::test_success_response_contracts_only_declare_kind_supported_keys -q
# 2 passed, 2 warnings

conda run -n dave-dev python -m pytest src/test/python/test/api/test_contract_assertions.py -q
# 104 passed

conda run -n dave-dev python tools/run_api_contract_checks.py
# api-contract-runner-tests: 12 passed
# contract-assertions: 104 passed
# endpoint-contracts: 732 passed, 2 warnings
# frontend-contracts: 55 passed, 2 warnings
# api-route-contracts: 47 passed, 12 warnings
```

## Known Gaps

- This preserves the current empty error-row behavior. If future Stingray
  versions return non-empty lag/coherence error rows, the contract will require
  those rows to match the frequency axis.
- Physical units and tolerance semantics remain outside the response contract
  layer.
