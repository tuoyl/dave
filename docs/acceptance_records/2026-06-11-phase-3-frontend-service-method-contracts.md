# Phase 3 Frontend Service Method Contracts

## Scope

- Added `FRONTEND_SERVICE_METHOD_CONTRACTS` as a machine-readable inventory of
  `service.js` methods.
- Recorded the endpoint and transport used by each public Service method.
- Added frontend contract tests that verify:
  - Service method names match the declared inventory;
  - endpoint-backed methods point to declared request contracts;
  - Service methods route through the expected transport pattern:
    `ajax-json`, `jquery-get`, `ajax-form`, `sse`, or the internal JSON helper.
- Preserved existing frontend code and endpoint names.

## Commands

```bash
python -m py_compile src/main/python/utils/endpoint_contracts.py src/test/python/test/api/test_frontend_contract.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_frontend_contract.py -q
conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py src/test/python/test/api/test_frontend_contract.py -q
conda run -n dave-dev python -m pytest src/test/python/test/api -q
git diff --check
```

Result:

- Frontend contract tests passed: 10 passed, 2 warnings.
- Endpoint plus frontend contract tests passed: 503 passed, 2 warnings.
- Full API test suite passed: 564 passed, 12 warnings.

## Contract Coverage

Frontend contract tests now fail when:

- a `service.js` method is added, removed, or renamed without updating the
  declared Service method inventory;
- a Service method points at an endpoint without a declared request contract;
- a Service method no longer routes through its expected transport pattern.

## Known Gaps

- These tests parse `service.js`; they do not execute browser JavaScript.
- Exact Service wrapper payload keys for query/object-wrapper methods are
  covered by
  `2026-06-12-phase-3-frontend-service-wrapper-payload-keys.md`. Methods that
  transparently pass caller-supplied `data` still rely on panel/factory payload
  contract tests for exact key coverage.
- The transport-pattern checks preserve the current legacy implementation and
  are intended as a migration guard, not as the final frontend API design.
