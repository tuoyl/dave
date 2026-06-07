# Phase 3 Joined Lightcurves Contract Slice

## Context

- Date: 2026-06-07
- Branch: `revive/refactor-foundation`
- Scope: Success response contract for joining two light curve series.

## Changes Made

- Added reusable API helpers for RATE-table light curve axes and
  `get_joined_lightcurves` payloads.
- Added a `/get_joined_lightcurves` success route test using the existing
  `Test_Input_2.lc` fixture for both input light curves.
- Verified the legacy response shape: two series, each with `values` and
  `error_values`.
- Registered success response metadata for `get_joined_lightcurves`.

## Scientific Impact

Affected workflows:

- Frontend workflows that compare or join two light curve files.

Behavior changed:

- No runtime behavior changed. This slice documents and tests the existing
  joined light curve response shape.

## Tests And Checks

Commands run:

```bash
python -m py_compile src/main/python/utils/endpoint_contracts.py src/test/python/test/api/api_fixture.py src/test/python/test/api/test_server.py src/test/python/test/api/test_endpoint_contracts.py
git diff --check
conda run -n dave-dev python -m pytest src/test/python/test/api/test_server.py::test_get_joined_lightcurves_for_local_lightcurve_file -q
conda run -n dave-dev python -m pytest src/test/python/test/api -q
conda run -n dave-dev python -m pytest src/test/python -q
```

Results:

- Targeted API test: `1 passed, 3 warnings`
- API tests: `63 passed, 4 warnings`
- Full Python suite: `104 passed, 8 warnings`

## Residual Risk

- This slice uses the same light curve fixture for both inputs, so it verifies
  response compatibility and representative numeric values but not different
  source/background combinations. Those should be covered by later scientific
  regression tests before refactoring the engine implementation.
