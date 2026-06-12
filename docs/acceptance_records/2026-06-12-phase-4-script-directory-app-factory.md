# Phase 4 Acceptance Record: Script Directory App Factory

Date: 2026-06-12

## Scope

- Parameterized `make_flask_app()` with an optional script directory.
- Allowed `create_app()` tests to construct an isolated Flask app with a custom
  script directory.
- Preserved the default global `scriptdir` behavior used by the script
  entrypoint.

## Validation

Commands run:

```bash
/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python -m pytest src/test/python/test/api/test_server.py::test_make_flask_app_uses_configured_script_directory src/test/python/test/api/test_server.py::test_create_app_accepts_configured_script_directory src/test/python/test/api/test_server.py::test_create_app_returns_flask_app -q
/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python -m py_compile src/main/python/server.py src/test/python/test/api/test_server.py
/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python tools/run_api_contract_checks.py --python /Users/tuoyouli/anaconda3/envs/dave-dev/bin/python
```

Results:

- Targeted app factory tests: `3 passed, 2 warnings`.
- Python compile check passed.
- API contract harness passed:
  - `15 passed` for API runner tests.
  - `105 passed` for contract assertions.
  - `795 passed, 2 warnings` for endpoint contracts.
  - `60 passed, 2 warnings` for frontend contracts.
  - `64 passed, 14 warnings` for API route contracts.

## Acceptance

- Flask template and static paths can now be verified without mutating global
  `scriptdir`.
- Future Electron startup refactors can pass script-directory configuration
  through the app factory in tests.
