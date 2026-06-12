# Phase 4 Acceptance Record: Server Startup Function

Date: 2026-06-12

## Scope

- Extracted server startup into `run_server()`.
- Preserved script entrypoint behavior by calling `run_server(app)` under
  `__main__`.
- Added a lifecycle test that verifies gevent startup, configured port usage,
  Flask debug mode, and threaded mode.

## Validation

Commands run:

```bash
/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python -m pytest src/test/python/test/api/test_server.py::test_run_server_starts_gevent_and_flask_app -q
/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python -m py_compile src/main/python/server.py src/test/python/test/api/test_server.py
/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python tools/run_api_contract_checks.py --python /Users/tuoyouli/anaconda3/envs/dave-dev/bin/python
```

Results:

- Targeted startup test: `1 passed, 2 warnings`.
- Python compile check passed.
- API contract harness passed:
  - `15 passed` for API runner tests.
  - `105 passed` for contract assertions.
  - `795 passed, 2 warnings` for endpoint contracts.
  - `60 passed, 2 warnings` for frontend contracts.
  - `58 passed, 14 warnings` for API route contracts.

## Acceptance

- Server startup behavior is now testable without invoking the module as a
  script.
- Future Electron startup and port-conflict refactors can target `run_server()`
  without changing route behavior.
