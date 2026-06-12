# Phase 5 Acceptance Record: Service Public Runtime Contract

Date: 2026-06-13

## Scope

- Added a runtime `Service` public method inventory assertion to
  `frontend_service_runtime.test.js`.
- Added the same public method inventory assertion to the Electron renderer
  frontend Service smoke.
- Preserved the existing `Service` method names and request behavior.
- Verified that extracted helper functions remain internal implementation
  details and do not appear as public `Service` instance methods.

## Validation

Commands run:

```bash
node --check src/main/js/electron/test/frontend_service_runtime.test.js
node --check src/main/js/electron/test/frontend_service_renderer_smoke_main.js
node src/main/js/electron/test/frontend_service_runtime.test.js
npm --prefix src/main/js/electron run smoke-frontend-service
/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python -m pytest src/test/python/test/api/test_frontend_contract.py -q
npm --prefix src/main/js/electron test
/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python tools/run_api_contract_checks.py --python /Users/tuoyouli/anaconda3/envs/dave-dev/bin/python
DAVE_PYTHON_COMMAND=/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python npm --prefix src/main/js/electron run smoke-phase4
```

Results:

- Node syntax checks passed.
- Frontend service runtime test passed.
- Electron frontend service smoke passed.
- Python frontend contract tests: `61 passed, 2 warnings`.
- Electron npm test suite passed.
- API contract harness passed:
  - `15 passed` for API runner tests.
  - `105 passed` for contract assertions.
  - `795 passed, 2 warnings` for endpoint contracts.
  - `61 passed, 2 warnings` for frontend contracts.
  - `75 passed, 14 warnings` for API route contracts.
- Electron Phase 4 smoke aggregate passed.

## Acceptance

- The runtime `Service` instance exposes exactly the expected legacy public
  methods used by the GUI.
- Frontend helper extraction can continue with a renderer-backed guard against
  public API drift.
