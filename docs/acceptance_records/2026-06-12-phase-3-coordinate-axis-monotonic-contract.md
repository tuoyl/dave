# Phase 3 Acceptance: Coordinate Axis Monotonic Contract

## Scope

This broadens response contract coverage for coordinate axes that the GUI treats
as ordered plot or analysis domains.

## Change

- Declared strictly increasing coordinate axes for lightcurve, Fourier,
  spectral-timing, energy-spectrum, pulse-search, and color-lightcurve response
  contracts.
- Kept scientific value series such as power, covariance, phase lag, rms, and
  count rates out of monotonic declarations unless they are explicit axes.
- Added a negative contract test for a non-increasing power-spectrum frequency
  axis.

## Acceptance Criteria

- Frequency, time, energy, count-rate, and frequency-range axes declared in
  `SUCCESS_RESPONSE_CONTRACTS` fail contract validation when repeated or
  decreasing values appear.
- The stricter declarations remain compatible with existing Flask route fixture
  responses.
- The aggregate API contract harness passes.

## Validation

```bash
conda run -n dave-dev python -m pytest src/test/python/test/api/test_contract_assertions.py::test_series_list_contract_rejects_non_increasing_declared_numeric_series src/test/python/test/api/test_contract_assertions.py::test_series_list_contract_rejects_non_increasing_declared_frequency_axis -q
# 2 passed

conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py::test_success_response_contracts_belong_to_declared_endpoints src/test/python/test/api/test_endpoint_contracts.py::test_success_response_contracts_only_declare_kind_supported_keys -q
# 2 passed, 2 warnings

conda run -n dave-dev python -m pytest src/test/python/test/api/test_contract_assertions.py -q
# 99 passed

conda run -n dave-dev python tools/run_api_contract_checks.py
# api-contract-runner-tests: 12 passed
# contract-assertions: 99 passed
# endpoint-contracts: 732 passed, 2 warnings
# frontend-contracts: 55 passed, 2 warnings
# api-route-contracts: 47 passed, 12 warnings
```

## Known Gaps

- The contract layer still checks ordering only. It does not validate physical
  units, bin widths, tolerance semantics, or whether range endpoints correspond
  to the submitted request parameters.
- `get_plot_data` is intentionally not declared monotonic because the selected
  plotted column can be user-controlled and may not be an ordered axis.
