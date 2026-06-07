# Phase 3 Model Plot Contract Slice

## Context

- Date: 2026-06-07
- Branch: `revive/refactor-foundation`
- Scope: Success response contract for model-generated plot data.

## Changes Made

- Added a reusable API payload helper for `get_plot_data_from_models`.
- Added a `/get_plot_data_from_models` success route test using a constant
  model and fixed x values.
- Registered success response metadata for `get_plot_data_from_models`.
- Updated response contract metadata tests to include the new covered endpoint.

## Scientific Impact

Affected workflows:

- Model visualization payload generation for frontend plotting.

Behavior changed:

- No runtime behavior changed. The new test documents the existing legacy
  response shape: one series per model plus a final summed series.

## Tests And Checks

Commands run:

```bash
python -m py_compile src/main/python/utils/endpoint_contracts.py src/test/python/test/api/api_fixture.py src/test/python/test/api/test_server.py src/test/python/test/api/test_endpoint_contracts.py
git diff --check
conda run -n dave-dev python -m pytest src/test/python/test/api -q
conda run -n dave-dev python -m pytest src/test/python -q
```

Results:

- API tests: `59 passed, 3 warnings`
- Full Python suite: `100 passed, 7 warnings`

## Residual Risk

- This slice covers deterministic constant-model plotting only. Composite
  models and frontend rendering still need separate contract or GUI smoke
  coverage before refactoring model UI code.
