# Acceptance Record: 2026-06-12 phase-3-model-x-values-monotonic-contract

## Scope

- Tightened `get_plot_data_from_models.x_values` request validation.
- Added a dedicated `strictly_increasing_numeric_list` request schema.
- Kept existing numeric item and non-empty validation for model plot X values.

## Change

- `x_values` for `/get_plot_data_from_models` must now be a non-empty,
  strictly increasing numeric list.
- Non-numeric and boolean values still fail with the existing `float` schema
  diagnostic.
- Empty lists and non-increasing values now fail with
  `strictly_increasing_numeric_list`.

## Commands

```bash
conda run -n dave-dev python -m py_compile src/main/python/utils/request_validation.py src/main/python/utils/endpoint_contracts.py src/test/python/test/api/test_endpoint_contracts.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py::test_json_contracts_reject_invalid_numeric_list_items src/test/python/test/api/test_endpoint_contracts.py::test_json_contracts_reject_boolean_numeric_list_items src/test/python/test/api/test_endpoint_contracts.py::test_json_contracts_reject_empty_non_empty_numeric_lists src/test/python/test/api/test_endpoint_contracts.py::test_json_contracts_reject_invalid_field_schemas src/test/python/test/api/test_endpoint_contracts.py::test_json_contracts_reject_non_increasing_numeric_list_items -q
conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py::test_json_contracts_reject_empty_non_empty_numeric_lists src/test/python/test/api/test_endpoint_contracts.py::test_json_contracts_reject_non_increasing_numeric_list_items -q
conda run -n dave-dev python tools/run_api_contract_checks.py
```

Result:

- Focused numeric-list contracts passed: `85 passed, 1 skipped, 2 warnings`.
- Focused empty/non-increasing contracts passed after removing the empty
  parameter skip: `2 passed, 2 warnings`.
- API contract runner tests passed: `12 passed`.
- Contract assertions passed: `104 passed`.
- Endpoint contracts passed: `761 passed, 2 warnings`.
- Frontend contracts passed: `58 passed, 2 warnings`.
- API route contracts passed: `47 passed, 12 warnings`.
- Aggregate API contract harness passed.

## Scientific Coverage

- This is a request-contract slice for model plot evaluation inputs.
- It prevents unordered model plot X axes from reaching the model evaluation
  layer.
- It does not change model formulas, fitting, or numerical outputs for valid
  strictly increasing X-axis payloads.

## Known Gaps

- The contract does not impose spacing rules or scientific suitability checks
  for a specific model or dataset.
