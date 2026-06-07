# Phase 3 Subscribe Contract Slice

## Context

- Date: 2026-06-07
- Branch: `revive/refactor-foundation`
- Scope: Success response contract for the GUI server-sent-events log stream.

## Changes Made

- Added an initial SSE comment chunk, `: connected`, when a client subscribes
  to `/subscribe`.
- Added a `/subscribe` success route test using Flask's test client with an
  unbuffered response.
- Verified the endpoint returns HTTP 200, `text/event-stream`, and the initial
  SSE comment chunk.
- Registered success response metadata for `subscribe`.

## Scientific Impact

Affected workflows:

- GUI/server log streaming through EventSource.

Behavior changed:

- `/subscribe` now emits a standards-compliant SSE comment immediately after
  connection. Browser EventSource clients ignore comments for `onmessage`, so
  this should not create a GUI log message.
- The immediate comment makes the stream observable and testable under Flask's
  test client, instead of blocking before a first published message.

## Tests And Checks

Commands run:

```bash
PYTHONPATH=src/main/python:src/test/python conda run -n dave-dev python -c "from test.api.api_fixture import get_test_client; client=get_test_client(); response=client.get('/subscribe', buffered=False); print(response.status_code); print(response.content_type); print(next(response.response)); response.close()"
python -m py_compile src/main/python/utils/gevent_helper.py src/main/python/utils/endpoint_contracts.py src/test/python/test/api/test_server.py src/test/python/test/api/test_endpoint_contracts.py
git diff --check
conda run -n dave-dev python -m pytest src/test/python/test/api/test_server.py::test_subscribe_route_opens_event_stream_and_sends_initial_comment -q
conda run -n dave-dev python -m pytest src/test/python/test/api -q
conda run -n dave-dev python -m pytest src/test/python -q
```

Results:

- Direct endpoint check: HTTP 200 with `text/event-stream; charset=utf-8` and
  first chunk `b': connected\n\n'`.
- Targeted API test: `1 passed, 2 warnings`
- API tests: `66 passed, 5 warnings`
- Full Python suite: `107 passed, 9 warnings`

## Residual Risk

- This slice verifies stream startup only. A later GUI or integration smoke
  test should verify an EventSource subscriber receives messages published
  through `/publish` and disconnects cleanly.
