# Phase 3 Response Contract Registry Slice

## Context

- Date: 2026-06-07
- Branch: `revive/refactor-foundation`
- Scope: Centralized metadata for API success response contracts already covered
  by tests.

## Changes Made

- Added `SUCCESS_RESPONSE_CONTRACTS` to `utils/endpoint_contracts.py`.
- Registered response shape metadata for currently tested success endpoints:
  - `get_dataset_schema`
  - `get_dataset_header`
  - `get_plot_data`
  - `get_lightcurve`
  - `get_power_density_spectrum`
  - `get_dynamical_spectrum`
  - `get_cross_spectrum`
- Added metadata tests to ensure response contracts point to declared endpoints
  and match the current set of API success contract tests.

## Scientific Impact

Affected workflows:

- None. This change centralizes contract metadata and does not alter runtime
  behavior.

Behavior changed:

- No runtime behavior changed.

## Tests And Checks

Commands run:

```bash
python -m py_compile src/main/python/utils/endpoint_contracts.py src/test/python/test/api/test_endpoint_contracts.py
conda run -n dave-dev python -m pytest src/test/python/test/api -q
conda run -n dave-dev python -m pytest src/test/python -q
```

Results:

- API tests: `57 passed, 3 warnings`
- Full Python suite: `98 passed, 7 warnings`

## Residual Risk

- The registry only includes endpoints with current success response tests.
  Remaining `Service` endpoints still need success contracts before they are
  added here.
