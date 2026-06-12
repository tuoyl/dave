# Phase 3 Acceptance Record: Bulk Plot Config Style Schema

Date: 2026-06-12

## Scope

- Hardened runtime request validation for `bulk_analisys.plotConfigs`.
- Required each bulk plot config item to include a `styles` object.
- Required `styles.title` to be a non-blank string because the frontend bulk workflow uses it when selecting plots, showing result groups, and creating derived bulk plot configs.
- Kept the validation scoped to `styles.title`; this does not apply the generic `get_plot_data.styles.type` enum to bulk plot configs.

## Files Changed

- `src/main/python/utils/request_validation.py`
- `src/test/python/test/api/api_fixture.py`
- `src/test/python/test/api/test_endpoint_contracts.py`

## Acceptance Checks

```bash
python -m py_compile src/main/python/utils/request_validation.py src/test/python/test/api/api_fixture.py src/test/python/test/api/test_endpoint_contracts.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py src/test/python/test/api/test_server.py::test_bulk_analisys_for_intermediate_lightcurve_file -q
conda run -n dave-dev python tools/run_api_contract_checks.py
```

## Result

- Focused endpoint plus bulk route check: 654 passed, 2 warnings.
- `tools/run_api_contract_checks.py`: passed.
  - API contract runner tests: 6 passed.
  - Contract assertion tests: 55 passed.
  - Endpoint contract tests: 653 passed.
  - Frontend contract tests: 40 passed.
  - API route contract tests: 47 passed.

## Notes

- This closes the earlier Phase 3 gap where bulk plot configs had only partial item-schema coverage.
- The bulk route success fixture now carries the same `styles.title` field required by the frontend workflow.
