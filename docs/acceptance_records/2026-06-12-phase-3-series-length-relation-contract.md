# Phase 3 Acceptance: Series Length Relation Contract

## Scope

This strengthens response contracts for endpoints where top-level series are
paired by position, such as an axis with plotted values or matching start/stop
arrays.

## Change

- Added zero-offset `series_length_relations` to existing `series-list`
  contracts for:
  - plot data `x`/`y`/`amplitude` and GTI start/stop pairs;
  - lightcurve time/count-rate/error/baseline and paired chunk statistic arrays;
  - power-spectrum, Lomb-Scargle, pulse-search, cross-spectrum, covariance,
    phase-lag, RMS, and RMS-vs-count-rate axis/value pairs;
  - bootstrap mean/error arrays;
  - divided color lightcurve time/value arrays;
  - joined lightcurve and model-value pairs.
- Added a negative contract test for power-spectrum frequency/power length
  drift.
- Updated an existing empty-`error_values` positive fixture so it still satisfies
  the stricter `get_plot_data` response contract.

## Acceptance Criteria

- Declared axis/value and start/stop pairs fail contract validation when their
  top-level `values` lengths drift.
- Existing Flask route fixture responses remain compatible with the stricter
  contract metadata.
- The aggregate API contract harness passes.

## Validation

```bash
conda run -n dave-dev python -m pytest src/test/python/test/api/test_contract_assertions.py::test_series_list_contract_rejects_declared_axis_value_length_relation_drift src/test/python/test/api/test_contract_assertions.py::test_series_list_contract_rejects_declared_series_length_relation_drift -q
# 2 passed

conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py::test_success_response_contracts_belong_to_declared_endpoints src/test/python/test/api/test_endpoint_contracts.py::test_success_response_contracts_only_declare_kind_supported_keys -q
# 2 passed, 2 warnings

conda run -n dave-dev python -m pytest src/test/python/test/api/test_contract_assertions.py -q
# 100 passed

conda run -n dave-dev python tools/run_api_contract_checks.py
# api-contract-runner-tests: 12 passed
# contract-assertions: 100 passed
# endpoint-contracts: 732 passed, 2 warnings
# frontend-contracts: 55 passed, 2 warnings
# api-route-contracts: 47 passed, 12 warnings
```

## Known Gaps

- Nested row lengths inside `numeric_value_object_series`, such as dynamical
  spectrum `power_by_time` rows versus `frequency`, are covered by
  `2026-06-12-phase-3-numeric-value-object-dimension-contract.md`.
- Non-rectangular matrix-like series in cross-spectrum responses still need a
  separate contract shape before their internal dimensions can be locked down.
