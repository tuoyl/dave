# Phase 3 Phaseogram Contract Slice

## Context

- Date: 2026-06-07
- Branch: `revive/refactor-foundation`
- Scope: Success response contract for phaseogram results.

## Changes Made

- Added a reusable API payload helper for `get_phaseogram`.
- Added a `/get_phaseogram` success route test using the existing `test.evt`
  fixture.
- Verified the legacy response shape:
  - phaseogram matrix;
  - phase bin edges;
  - time bin edges;
  - mean phase values;
  - folded profile;
  - profile error distribution.
- Registered success response metadata for `get_phaseogram`.

## Scientific Impact

Affected workflows:

- Phaseogram and folded-profile timing analysis on event data.

Behavior changed:

- No runtime behavior changed. This slice documents and tests the existing
  response shape and representative numeric values for fixed phaseogram
  parameters.

## Tests And Checks

Commands run:

```bash
PYTHONPATH=src/main/python:src/test/python conda run -n dave-dev python -c "import json; from test.api.api_fixture import get_test_client, local_event_file, event_axis; client=get_test_client(); payload={'filename': local_event_file(), 'bck_filename': '', 'gti_filename': '', 'filters': [], 'axis': event_axis(), 'dt': '16', 'f': '0.01', 'nph': '16', 'nt': '8', 'fdot': '0', 'fddot': '0'}; r=client.post('/get_phaseogram', json=payload); print(r.status_code); print(r.get_data(as_text=True)[:2000])"
python -m py_compile src/main/python/utils/endpoint_contracts.py src/test/python/test/api/api_fixture.py src/test/python/test/api/test_server.py src/test/python/test/api/test_endpoint_contracts.py
git diff --check
conda run -n dave-dev python -m pytest src/test/python/test/api/test_server.py::test_get_phaseogram_for_local_events_file -q
conda run -n dave-dev python -m pytest src/test/python/test/api -q
conda run -n dave-dev python -m pytest src/test/python -q
```

Results:

- Direct endpoint check: HTTP 200 with six series.
- Targeted API test: `1 passed, 3 warnings`
- API tests: `69 passed, 5 warnings`
- Full Python suite: `110 passed, 9 warnings`

## Residual Risk

- This slice covers a fixed pulse frequency without binary-parameter
  corrections. Binary parameters, different bin counts, and frontend rendering
  still need separate regression or GUI smoke coverage.
