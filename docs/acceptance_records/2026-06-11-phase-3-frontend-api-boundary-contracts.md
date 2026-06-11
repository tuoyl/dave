# Phase 3 Frontend API Boundary Contracts

## Scope

- Added first-party frontend source scanning helpers to
  `test_frontend_contract.py`.
- Added a contract test that forbids raw server transport calls outside
  `service.js`, including:
  - `$.ajax(...)`;
  - `$.get(...)`;
  - `new EventSource(...)`;
  - direct `make_ajax_call(...)`.
- Added a contract test that requires every first-party `service.<method>` call
  outside `service.js` to reference a method declared in
  `FRONTEND_SERVICE_METHOD_CONTRACTS`.
- Reused the same first-party source traversal for renderer Electron API usage
  scanning.
- Did not change frontend runtime behavior.

## Commands

```bash
python -m py_compile src/test/python/test/api/test_frontend_contract.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_frontend_contract.py -q
conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py src/test/python/test/api/test_frontend_contract.py -q
conda run -n dave-dev python -m pytest src/test/python/test/api -q
git diff --check
```

Result:

- Frontend contract tests passed: 18 passed, 2 warnings.
- Endpoint plus frontend contract tests passed: 511 passed, 2 warnings.
- Full API test suite passed: 575 passed, 12 warnings.

## Contract Coverage

Frontend contract tests now fail when:

- a first-party frontend file bypasses `service.js` with raw server transport;
- a first-party frontend file calls a Service method that is not declared in
  `FRONTEND_SERVICE_METHOD_CONTRACTS`.

## Known Gaps

- These tests parse source files; they do not execute browser JavaScript.
- Dynamic method calls that are assembled from strings are not detected.
- UI panel payload object construction still needs deeper per-workflow checks.
