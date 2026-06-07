# Phase 3 Divided Lightcurves From Colors Contract Slice

## Context

- Date: 2026-06-07
- Branch: `revive/refactor-foundation`
- Scope: Success response contract for color-filtered light curve ratios.

## Changes Made

- Added reusable API helpers for frontend-style `ColorSelector` filters.
- Added a `/get_divided_lightcurves_from_colors` success route test using the
  existing `test.evt` fixture.
- Verified the legacy response shape:
  - total source count rate and errors;
  - selected color ratio and errors;
  - shared time axis;
  - GTI start and stop arrays.
- Registered success response metadata for
  `get_divided_lightcurves_from_colors`.

## Scientific Impact

Affected workflows:

- Softness and hardness intensity diagrams driven by event color filters.
- Color-ratio light curve panels that share data with frontend linked plots.

Behavior changed:

- No runtime behavior changed. This slice documents and tests the existing
  response shape and representative numeric values for two PHA color ranges.

## Tests And Checks

Commands run:

```bash
PYTHONPATH=src/main/python:src/test/python conda run -n dave-dev python -c "import json; from test.api.api_fixture import get_test_client, local_event_file, event_axis; client=get_test_client(); filters=[{'source':'ColorSelector','table':'EVENTS','column':'Color_B','replaceColumn':'PHA','from':257,'to':512},{'source':'ColorSelector','table':'EVENTS','column':'Color_A','replaceColumn':'PHA','from':1,'to':256}]; payload={'filename':local_event_file(),'bck_filename':'','gti_filename':'','filters':filters,'axis':event_axis(),'dt':'16'}; r=client.post('/get_divided_lightcurves_from_colors', json=payload); print(r.status_code); print(r.get_data(as_text=True)[:4000])"
python -m py_compile src/main/python/utils/endpoint_contracts.py src/test/python/test/api/api_fixture.py src/test/python/test/api/test_server.py src/test/python/test/api/test_endpoint_contracts.py
git diff --check
conda run -n dave-dev python -m pytest src/test/python/test/api/test_server.py::test_get_divided_lightcurves_from_colors_for_local_events_file -q
conda run -n dave-dev python -m pytest src/test/python/test/api -q
conda run -n dave-dev python -m pytest src/test/python -q
```

Results:

- Direct endpoint check: HTTP 200 with five series.
- Targeted API test: `1 passed, 3 warnings`
- API tests: `70 passed, 5 warnings`
- Full Python suite: `111 passed, 9 warnings`

## Residual Risk

- This slice covers the two-filter B/A color-ratio path. The four-filter
  color-color diagram path, RMF-backed energy filters, and linked frontend plot
  rendering still need separate coverage.
