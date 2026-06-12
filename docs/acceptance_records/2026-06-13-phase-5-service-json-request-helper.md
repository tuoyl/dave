# Phase 5 Acceptance Record: Service JSON Request Helper

Date: 2026-06-13

## Scope

- Added `make_service_json_request()` in `service.js`.
- Routed simple JSON passthrough wrappers through the shared helper.
- Preserved endpoint names, request payload arguments, callbacks, and returned
  AJAX request objects.
- Left special payload wrappers unchanged:
  - `append_file_to_dataset()`
  - `request_intermediate_files()`
  - `clear_cache()`
- Updated frontend static contracts to discover and verify JSON endpoints
  through the shared helper.

## Validation

Commands run:

```bash
node --check src/main/js/electron/test/frontend_service_runtime.test.js
node src/main/js/electron/test/frontend_service_runtime.test.js
/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python -m pytest src/test/python/test/api/test_frontend_contract.py -q
npm --prefix src/main/js/electron test
npm --prefix src/main/js/electron run smoke-frontend-service
/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python tools/run_api_contract_checks.py --python /Users/tuoyouli/anaconda3/envs/dave-dev/bin/python
DAVE_PYTHON_COMMAND=/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python npm --prefix src/main/js/electron run smoke-phase4
```

Results:

- Node syntax check passed.
- Frontend service runtime test passed.
- Python frontend contract tests: `61 passed, 2 warnings`.
- Electron npm test suite passed.
- Electron frontend service smoke passed.
- API contract harness passed:
  - `15 passed` for API runner tests.
  - `105 passed` for contract assertions.
  - `795 passed, 2 warnings` for endpoint contracts.
  - `61 passed, 2 warnings` for frontend contracts.
  - `75 passed, 14 warnings` for API route contracts.
- Electron Phase 4 smoke aggregate passed.

## Acceptance

- Simple JSON request wrappers no longer duplicate direct
  `make_ajax_call(endpoint, data, fn)` forwarding.
- Static frontend contracts verify both direct JSON wrappers and the shared JSON
  request helper form.
- Runtime coverage continues to execute every current JSON request wrapper.
