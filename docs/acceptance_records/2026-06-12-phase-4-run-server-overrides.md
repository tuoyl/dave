# Phase 4 Acceptance Record: Run Server Overrides

Date: 2026-06-12

## Scope

- Added optional `port` and `debug` arguments to `run_server()`.
- Preserved the existing default behavior that reads `server_port` and
  `CONFIG.DEBUG_MODE`.
- Added a direct server startup test that verifies explicit overrides are passed
  to both gevent startup and Flask runtime.

## Validation

Commands run:

```bash
/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python -m pytest src/test/python/test/api/test_server.py::test_run_server_starts_gevent_and_flask_app src/test/python/test/api/test_server.py::test_run_server_accepts_explicit_port_and_debug -q
/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python -m py_compile src/main/python/server.py src/test/python/test/api/test_server.py
/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python tools/run_api_contract_checks.py --python /Users/tuoyouli/anaconda3/envs/dave-dev/bin/python
```

Results:

- Targeted run server tests: `2 passed, 2 warnings`.
- Python compile check passed.
- API contract harness passed:
  - `15 passed` for API runner tests.
  - `105 passed` for contract assertions.
  - `795 passed, 2 warnings` for endpoint contracts.
  - `60 passed, 2 warnings` for frontend contracts.
  - `73 passed, 14 warnings` for API route contracts.

## Acceptance

- Server startup can be exercised with explicit port and debug values in tests
  and future GUI integration harnesses.
- Legacy startup behavior remains available when no overrides are provided.
