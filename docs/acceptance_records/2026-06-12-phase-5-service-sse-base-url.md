# Phase 5 Acceptance Record: Service SSE Base URL

Date: 2026-06-12

## Scope

- Updated `Service.subscribe_to_server_messages()` to create its EventSource
  from `thisService.base_url + "/subscribe"`.
- Kept the existing `/subscribe` backend endpoint contract unchanged.
- Updated frontend runtime, renderer smoke, and Python static contract tests to
  require the same base URL behavior as other `Service` requests.

## Validation

Commands run:

```bash
node --check src/main/js/electron/test/frontend_service_runtime.test.js
node --check src/main/js/electron/test/frontend_service_renderer_smoke_main.js
node src/main/js/electron/test/frontend_service_runtime.test.js
/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python -m pytest src/test/python/test/api/test_frontend_contract.py -q
npm --prefix src/main/js/electron test
npm --prefix src/main/js/electron run smoke-frontend-service
/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python tools/run_api_contract_checks.py --python /Users/tuoyouli/anaconda3/envs/dave-dev/bin/python
DAVE_PYTHON_COMMAND=/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python npm --prefix src/main/js/electron run smoke-phase4
```

Results:

- Node syntax checks passed.
- Frontend service runtime test passed.
- Python frontend contract tests: `60 passed, 2 warnings`.
- Electron npm test suite passed.
- Electron frontend service smoke passed.
- API contract harness passed:
  - `15 passed` for API runner tests.
  - `105 passed` for contract assertions.
  - `795 passed, 2 warnings` for endpoint contracts.
  - `60 passed, 2 warnings` for frontend contracts.
  - `75 passed, 14 warnings` for API route contracts.
- Electron Phase 4 smoke aggregate passed.

## Acceptance

- SSE subscriptions now respect the configured `Service` base URL.
- Existing EventSource message forwarding and error logging behavior remains
  covered by runtime and renderer tests.
