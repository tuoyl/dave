# Phase 3 Divided Lightcurve Dataset Contract Slice

## Context

- Date: 2026-06-07
- Branch: `revive/refactor-foundation`
- Scope: Success response contract for dividing two light curve datasets.

## Changes Made

- Added reusable API helpers for local light curve fixtures and
  `get_divided_lightcurve_ds` payloads.
- Added a `/get_divided_lightcurve_ds` success route test using the existing
  `Test_Input_2.lc` fixture.
- Verified the legacy response shape: a JSON string cache key for the derived
  dataset.
- Verified the returned cache key is registered in the backend dataset cache.
- Registered success response metadata for `get_divided_lightcurve_ds`.

## Scientific Impact

Affected workflows:

- Light curve ratio dataset generation used by frontend workflows that derive a
  new dataset from two light curves.

Behavior changed:

- No runtime behavior changed. This slice documents and tests the existing
  cache-key response contract.

## Tests And Checks

Commands run:

```bash
PYTHONPATH=src/main/python:src/test/python conda run -n dave-dev python -c "import os; from test.api.api_fixture import get_test_client; from test.fixture import TEST_RESOURCES; client=get_test_client(); f=os.path.abspath(os.path.join(TEST_RESOURCES, 'Test_Input_2.lc')); payload={'lc0_filename': f, 'lc1_filename': f, 'lc0_bck_filename': '', 'lc1_bck_filename': ''}; r=client.post('/get_divided_lightcurve_ds', json=payload); print(r.status_code); print(r.get_data(as_text=True))"
python -m py_compile src/main/python/utils/endpoint_contracts.py src/test/python/test/api/api_fixture.py src/test/python/test/api/test_server.py src/test/python/test/api/test_endpoint_contracts.py
git diff --check
conda run -n dave-dev python -m pytest src/test/python/test/api/test_server.py::test_get_divided_lightcurve_ds_returns_cached_dataset_key -q
conda run -n dave-dev python -m pytest src/test/python/test/api -q
conda run -n dave-dev python -m pytest src/test/python -q
```

Results:

- Direct endpoint check: HTTP 200 with a JSON cache-key string.
- Targeted API test: `1 passed, 3 warnings`
- API tests: `62 passed, 4 warnings`
- Full Python suite: `103 passed, 8 warnings`

## Residual Risk

- This slice uses the same light curve fixture for both inputs, so it verifies
  response shape and cache behavior but not scientifically varied numerator and
  denominator data. A later science regression should cover mismatched and
  background-subtracted light curve inputs.
