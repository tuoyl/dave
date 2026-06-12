# Phase 4 Acceptance Record: Shutdown Unavailable Response

Date: 2026-06-12

## Scope

- Updated `shutdown_server()` to return shutdown availability instead of calling
  `exit()` when the Werkzeug shutdown hook is missing.
- Updated `/shutdown` to report unavailable shutdown with HTTP 503.
- Added tests for both missing-hook behavior and successful hook invocation.

## Validation

Commands run:

```bash
/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python -m pytest src/test/python/test/api/test_server.py::test_shutdown_route_reports_unavailable_server_shutdown_hook src/test/python/test/api/test_server.py::test_shutdown_server_calls_werkzeug_shutdown_hook -q
/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python -m py_compile src/main/python/server.py src/test/python/test/api/test_server.py
/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python tools/run_api_contract_checks.py --python /Users/tuoyouli/anaconda3/envs/dave-dev/bin/python
```

Results:

- Targeted shutdown tests: `2 passed, 2 warnings`.
- Python compile check passed.
- API contract harness passed:
  - `15 passed` for API runner tests.
  - `105 passed` for contract assertions.
  - `795 passed, 2 warnings` for endpoint contracts.
  - `60 passed, 2 warnings` for frontend contracts.
  - `57 passed, 14 warnings` for API route contracts.

## Acceptance

- `/shutdown` no longer terminates embedded test or app processes when the
  Werkzeug shutdown hook is unavailable.
- Server lifecycle behavior is now observable through status codes and covered
  by route tests.
