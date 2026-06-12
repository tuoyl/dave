# Acceptance Record: 2026-06-12 phase-3-model-x-values-nonempty-contract

## Scope

- Tightened the `get_plot_data_from_models` request contract for `x_values`.
- Added `non_empty_numeric_list` request schema validation.
- Kept existing numeric item validation for model plot X values.
- Preserved backend model evaluation behavior for valid payloads.

## Commands

```bash
conda run -n dave-dev python -m py_compile src/main/python/utils/request_validation.py src/main/python/utils/endpoint_contracts.py src/test/python/test/api/test_endpoint_contracts.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py -q
conda run -n dave-dev python tools/run_api_contract_checks.py
```

Result:

- Endpoint contracts passed: `657 passed, 2 warnings`.
- API contract runner tests passed: `6 passed`.
- Contract assertions passed: `93 passed`.
- Frontend contracts passed: `49 passed, 2 warnings`.
- API route contracts passed: `47 passed, 12 warnings`.
- Aggregate API contract harness passed.

## Scientific Coverage

- This is a request-contract slice for model-plot evaluation inputs.
- It prevents empty X-axis requests from reaching the model evaluation layer.
- It does not change model formulas, fitting, or numerical outputs for valid
  non-empty X-axis payloads.

## Known Gaps

- Monotonicity is now covered by
  `2026-06-12-phase-3-model-x-values-monotonic-contract.md`.
- The contract does not impose spacing rules or scientific suitability checks
  for a specific model or dataset.
