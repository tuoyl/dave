# Phase 3 Acceptance Record: Plot Style Label Schema Validation

Date: 2026-06-12

## Scope

- Hardened runtime request validation for `get_plot_data` `styles` payloads.
- Required `styles.labels` to be a list of non-blank strings, matching the frontend plotting code that indexes labels during rendering, hover events, and settings updates.
- Required three labels for style types that read a z/color label: `3d`, `colors_ligthcurve`, and `scatter_colored`.
- Kept `styles.title` optional because the frontend `getTitle()` path explicitly supports missing titles.

## Files Changed

- `src/main/python/utils/request_validation.py`
- `src/test/python/test/api/api_fixture.py`
- `src/test/python/test/api/test_endpoint_contracts.py`

## Acceptance Checks

```bash
python -m py_compile src/main/python/utils/request_validation.py src/test/python/test/api/api_fixture.py src/test/python/test/api/test_endpoint_contracts.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py -q
conda run -n dave-dev python tools/run_api_contract_checks.py
```

## Result

- `test_endpoint_contracts.py`: 649 passed, 2 warnings.
- `tools/run_api_contract_checks.py`: passed.
  - API contract runner tests: 6 passed.
  - Contract assertion tests: 55 passed.
  - Endpoint contract tests: 649 passed.
  - Frontend contract tests: 39 passed.
  - API route contract tests: 47 passed.

## Notes

- This closes another Phase 3 contract gap where the backend accepted payloads that the frontend could not render reliably.
- The validation remains intentionally conservative by not enumerating every legacy plot style type yet.
