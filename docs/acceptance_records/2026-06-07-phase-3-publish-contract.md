# Phase 3 Publish Contract Slice

## Context

- Date: 2026-06-07
- Branch: `revive/refactor-foundation`
- Scope: Success response contract for the GUI log publish endpoint.

## Changes Made

- Fixed `/publish` so a successful request returns an explicit empty response
  after forwarding the message to the gevent helper.
- Added a `/publish` success route test that monkeypatches the gevent helper
  and verifies the message is passed through.
- Registered success response metadata for `publish`.
- Updated response contract metadata tests to include the new covered endpoint.

## Scientific Impact

Affected workflows:

- GUI/server logging message plumbing.

Behavior changed:

- `/publish` no longer raises a Flask `TypeError` on successful requests under
  modern Flask. It now returns the same legacy empty response shape used by
  other no-payload endpoints.

## Tests And Checks

Commands run:

```bash
PYTHONPATH=src/main/python:src/test/python conda run -n dave-dev python -c "from test.api.api_fixture import get_test_client; client = get_test_client(); response = client.post('/publish', json={'message': 'ping'}); print(response.status_code); print(response.get_data(as_text=True))"
python -m py_compile src/main/python/server.py src/main/python/utils/endpoint_contracts.py src/test/python/test/api/test_server.py src/test/python/test/api/test_endpoint_contracts.py
git diff --check
conda run -n dave-dev python -m pytest src/test/python/test/api -q
conda run -n dave-dev python -m pytest src/test/python -q
```

Results:

- Pre-fix direct `/publish` check failed with `TypeError: The view function for
  'publish' did not return a valid response`.
- API tests: `61 passed, 3 warnings`
- Full Python suite: `102 passed, 7 warnings`

## Residual Risk

- This slice verifies publish dispatch and HTTP response shape. It does not
  exercise a live EventSource subscriber; that belongs in a later GUI/Electron
  smoke test.
