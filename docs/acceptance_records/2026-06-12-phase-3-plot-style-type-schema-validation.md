# Phase 3 Acceptance Record: Plot Style Type Schema Validation

Date: 2026-06-12

## Scope

- Hardened runtime request validation for `get_plot_data.styles.type`.
- Added a backend enum for the plot style types currently handled by the generic frontend `Plot.getPlotlyConfig` path:
  - `2d`
  - `3d`
  - `colors_ligthcurve`
  - `scatter`
  - `scatter_colored`
  - `scatter_with_errors`
- Kept endpoint names, response shapes, and scientific behavior unchanged.

## Files Changed

- `src/main/python/utils/request_validation.py`
- `src/test/python/test/api/test_endpoint_contracts.py`

## Acceptance Checks

```bash
python -m py_compile src/main/python/utils/request_validation.py src/test/python/test/api/test_endpoint_contracts.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py -q
conda run -n dave-dev python tools/run_api_contract_checks.py
```

## Result

- `test_endpoint_contracts.py`: 650 passed, 2 warnings.
- `tools/run_api_contract_checks.py`: passed.
  - API contract runner tests: 6 passed.
  - Contract assertion tests: 55 passed.
  - Endpoint contract tests: 650 passed.
  - Frontend contract tests: 39 passed.
  - API route contract tests: 47 passed.

## Notes

- Unknown generic plot style types now fail with a structured `invalid_json_field_schema` error instead of reaching frontend rendering code that has no matching branch.
- The enum intentionally follows the existing frontend spelling, including `colors_ligthcurve`, to preserve the current GUI/server contract.
