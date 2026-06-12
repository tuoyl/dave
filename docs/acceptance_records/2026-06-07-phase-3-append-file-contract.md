# Phase 3 Append File Contract Slice

## Context

- Date: 2026-06-07
- Branch: `revive/refactor-foundation`
- Scope: Success response contract for appending one dataset file to another.

## Changes Made

- Added a reusable API payload helper for `append_file_to_dataset`.
- Added an `/append_file_to_dataset` success route test using the existing
  `test.evt` fixture for both source and appended input.
- Verified the legacy response shape: a JSON string cache key for the appended
  dataset.
- Verified the returned cache key is registered in the backend dataset cache.
- Registered success response metadata for `append_file_to_dataset`.

## Scientific Impact

Affected workflows:

- GUI workflows that append compatible event/light curve files into a derived
  cached dataset.

Behavior changed:

- No runtime behavior changed. This slice documents and tests the existing
  cache-key response contract.

## Tests And Checks

Commands run:

```bash
PYTHONPATH=src/main/python:src/test/python conda run -n dave-dev python -c "import json; from test.api.api_fixture import get_test_client, local_event_file; client=get_test_client(); f=local_event_file(); payload={'filename': f, 'nextfile': f}; r=client.post('/append_file_to_dataset', json=payload); print(r.status_code); print(r.get_data(as_text=True))"
python -m py_compile src/main/python/utils/endpoint_contracts.py src/test/python/test/api/api_fixture.py src/test/python/test/api/test_server.py src/test/python/test/api/test_endpoint_contracts.py
git diff --check
conda run -n dave-dev python -m pytest src/test/python/test/api/test_server.py::test_append_file_to_dataset_returns_cached_dataset_key -q
conda run -n dave-dev python -m pytest src/test/python/test/api -q
conda run -n dave-dev python -m pytest src/test/python -q
```

Results:

- Direct endpoint check: HTTP 200 with a JSON cache-key string.
- Targeted API test: `1 passed, 3 warnings`
- API tests: `65 passed, 5 warnings`
- Full Python suite: `106 passed, 9 warnings`

## Residual Risk

- This slice appends the same event fixture to itself to verify response and
  cache behavior. Distinct shifted event-file append behavior is now covered by
  `2026-06-12-phase-2-append-shifted-event-regression.md`. Incompatible types
  and light curve bin-size mismatches are now covered by
  `2026-06-12-phase-2-append-rejection-regressions.md`.
