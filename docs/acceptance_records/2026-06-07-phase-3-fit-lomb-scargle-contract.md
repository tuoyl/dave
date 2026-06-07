# Phase 3 Fit Lomb-Scargle Contract Slice

## Context

- Date: 2026-06-07
- Branch: `revive/refactor-foundation`
- Scope: Success response contract for fitting a Lomb-Scargle periodogram.

## Changes Made

- Added a reusable API payload helper for `get_fit_lomb_scargle_result`.
- Added a `/get_fit_lomb_scargle_result` success route test using the existing
  `test.evt` fixture and a single constant model.
- Used a narrow frequency range to keep the contract test fast while still
  exercising the real Lomb-Scargle fitting path.
- Verified the legacy response shape:
  - fitted model parameter array;
  - fit statistic map.
- Avoided asserting exact optimizer output because repeated calls can converge
  to different local optima while preserving the same response contract.
- Registered success response metadata for `get_fit_lomb_scargle_result`.

## Scientific Impact

Affected workflows:

- Lomb-Scargle model fitting with frontend-selected model definitions.

Behavior changed:

- No runtime behavior changed. This slice documents and tests the existing
  constant-model fitting response shape for a fixture Lomb-Scargle periodogram.

## Tests And Checks

Commands run:

```bash
PYTHONPATH=src/main/python:src/test/python conda run -n dave-dev python -c "import json, time; from test.api.api_fixture import get_test_client, lomb_scargle_payload; client=get_test_client(); payload=lomb_scargle_payload(); payload['freq_range']=[0.001,0.005]; payload['models']=[{'type':'Const','amplitude':0.01}]; t=time.time(); r=client.post('/get_fit_lomb_scargle_result', json=payload); print('elapsed', round(time.time()-t, 3)); print(r.status_code); print(r.get_data(as_text=True)[:4000])"
python -m py_compile src/main/python/utils/endpoint_contracts.py src/test/python/test/api/api_fixture.py src/test/python/test/api/test_server.py src/test/python/test/api/test_endpoint_contracts.py
git diff --check
conda run -n dave-dev python -m pytest src/test/python/test/api/test_server.py::test_get_fit_lomb_scargle_result_for_local_events_file -q
conda run -n dave-dev python -m pytest src/test/python/test/api -q
conda run -n dave-dev python -m pytest src/test/python -q
```

Results:

- Direct endpoint check: HTTP 200 with parameter and statistic series.
- Targeted API test: `1 passed, 3 warnings`
- API tests: `72 passed, 5 warnings`
- Full Python suite: `113 passed, 9 warnings`

## Residual Risk

- This slice covers a single constant model and a narrow frequency range.
  Composite models, priors, sampling parameters, broader periodograms, and
  frontend fit-panel rendering still need separate coverage.
- The endpoint can take noticeably longer than most API tests, and optimizer
  results can vary between repeated calls. The test intentionally validates
  response contract fields and finite numeric values rather than exact fitted
  parameter values.
