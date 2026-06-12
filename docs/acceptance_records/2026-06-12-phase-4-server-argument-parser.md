# Phase 4 Acceptance Record: Server Argument Parser

Date: 2026-06-12

## Scope

- Extracted Python server command-line argument parsing into
  `parse_server_args()`.
- Preserved legacy positional arguments for log directory, script directory,
  port, and build version.
- Added direct tests for import-safe defaults, full script-entrypoint values,
  and empty legacy arguments.

## Validation

Commands run:

```bash
/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python -m pytest src/test/python/test/api/test_server.py::test_parse_server_args_returns_import_safe_defaults src/test/python/test/api/test_server.py::test_parse_server_args_reads_script_entrypoint_values src/test/python/test/api/test_server.py::test_parse_server_args_ignores_empty_legacy_values src/test/python/test/api/test_server.py::test_run_server_starts_gevent_and_flask_app -q
/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python -m py_compile src/main/python/server.py src/test/python/test/api/test_server.py
/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python tools/run_api_contract_checks.py --python /Users/tuoyouli/anaconda3/envs/dave-dev/bin/python
```

Results:

- Targeted argument/startup tests: `4 passed, 2 warnings`.
- Python compile check passed.
- API contract harness passed:
  - `15 passed` for API runner tests.
  - `105 passed` for contract assertions.
  - `795 passed, 2 warnings` for endpoint contracts.
  - `60 passed, 2 warnings` for frontend contracts.
  - `61 passed, 14 warnings` for API route contracts.

## Acceptance

- Python server startup arguments are now testable without invoking the module
  as a script.
- Future Electron startup refactors can validate the Python command arguments
  against `parse_server_args()`.
