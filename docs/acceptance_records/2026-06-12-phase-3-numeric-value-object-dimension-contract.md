# Phase 3 Acceptance: Numeric Value Object Dimension Contract

## Scope

This closes the response-contract gap for nested numeric value-object rows whose
column count must match a top-level axis.

## Change

- Added `numeric_value_object_dimensions` success-response metadata.
- Added assertion support for checking each row in a declared numeric
  value-object series against a declared top-level column axis.
- Declared `get_dynamical_spectrum.power_by_time` rows as matching the
  `frequency` axis length.
- Added a negative contract test for a dynamical-spectrum `power_by_time` row
  whose column count drifts from `frequency`.
- Extended endpoint metadata meta-tests so value-object dimensions can only be
  declared for known numeric value-object series.

## Acceptance Criteria

- Dynamical spectrum responses fail contract validation when any
  `power_by_time` row no longer matches the frequency-axis length.
- Metadata validation rejects value-object dimensions declared on unsupported
  series.
- Existing Flask route fixture responses remain compatible with the stricter
  nested-row dimension contract.
- The aggregate API contract harness passes.

## Validation

```bash
conda run -n dave-dev python -m pytest src/test/python/test/api/test_contract_assertions.py::test_series_list_contract_rejects_declared_numeric_value_object_dimension_drift -q
# 1 passed

conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py::test_success_response_contracts_belong_to_declared_endpoints src/test/python/test/api/test_endpoint_contracts.py::test_success_response_contracts_only_declare_kind_supported_keys -q
# 2 passed, 2 warnings

conda run -n dave-dev python -m pytest src/test/python/test/api/test_contract_assertions.py -q
# 101 passed

conda run -n dave-dev python tools/run_api_contract_checks.py
# api-contract-runner-tests: 12 passed
# contract-assertions: 101 passed
# endpoint-contracts: 732 passed, 2 warnings
# frontend-contracts: 55 passed, 2 warnings
# api-route-contracts: 47 passed, 12 warnings
```

## Known Gaps

- This contract covers nested `{"values": [...]}` row dimensions.
  Non-rectangular matrix-like cross-spectrum lag/coherence arrays are covered by
  `2026-06-12-phase-3-nonrectangular-matrix-row-dimension-contract.md`.
- Physical bin units and tolerance semantics remain outside the response
  contract layer.
