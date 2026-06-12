# Phase 3 Acceptance Record: Plot Style Type Drift Contract

Date: 2026-06-12

## Scope

- Added frontend contract coverage that compares the backend `PLOT_STYLE_TYPES`
  enum with the generic frontend `Plot.getPlotlyConfig` style branches.
- This prevents future frontend plot-style changes from drifting away from the
  runtime request validation contract.
- No runtime behavior changed in this slice.

## Files Changed

- `src/test/python/test/api/test_frontend_contract.py`

## Acceptance Checks

```bash
python -m py_compile src/test/python/test/api/test_frontend_contract.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_frontend_contract.py -q
conda run -n dave-dev python tools/run_api_contract_checks.py
```

## Result

- `test_frontend_contract.py`: 40 passed, 2 warnings.
- `tools/run_api_contract_checks.py`: passed.
  - API contract runner tests: 6 passed.
  - Contract assertion tests: 55 passed.
  - Endpoint contract tests: 650 passed.
  - Frontend contract tests: 40 passed.
  - API route contract tests: 47 passed.

## Notes

- The test extracts frontend type branches from `plot.js` instead of duplicating
  the expected list in the test file.
- This is a maintenance harness improvement for Phase 3 endpoint contract work.
