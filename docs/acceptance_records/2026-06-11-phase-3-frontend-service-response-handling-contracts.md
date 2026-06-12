# Phase 3 Frontend Service Response Handling Contracts

## Scope

- Added static frontend contract tests for current Service response handling.
- Verified `make_ajax_call` keeps:
  - success callback dispatch through `fn`;
  - error callback fallback through `errorFn` when provided, otherwise `fn`;
  - synchronous exception forwarding as `{ "error": e }`;
  - null return after caught synchronous exceptions.
- Verified direct Service wrappers keep their legacy response handlers:
  - upload success, error, and progress callbacks;
  - dataset schema success callback with `params` forwarding and `errorFn`
    failure callback;
  - dataset header and RMF GET wrappers using `fn` for success and failure;
  - append-file wrapper forwarding `params` on success and `errorFn` on error.
- Verified SSE subscription still forwards `e.data` to `fn` and logs handler
  exceptions.
- Did not change `service.js` or backend runtime behavior.

## Commands

```bash
python -m py_compile src/test/python/test/api/test_frontend_contract.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_frontend_contract.py -q
conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py src/test/python/test/api/test_frontend_contract.py -q
conda run -n dave-dev python -m pytest src/test/python/test/api -q
git diff --check
```

Result:

- Frontend contract tests passed: 16 passed, 2 warnings.
- Endpoint plus frontend contract tests passed: 509 passed, 2 warnings.
- Full API test suite passed: 573 passed, 12 warnings.

## Contract Coverage

Frontend contract tests now fail when a future refactor breaks the current
Service success, failure, synchronous exception, upload progress, or SSE message
callback paths.

## Known Gaps

- Static Python checks parse `service.js`; the Node VM runtime harness in
  `src/main/js/electron/test/frontend_service_runtime.test.js` now executes the
  legacy Service callbacks without requiring a browser.
- A later renderer-level smoke now executes a representative Service callback
  subset in a hidden BrowserWindow; broader DOM- or jQuery-heavy frontend
  rewrites still need workflow-level browser coverage.
- These tests preserve legacy callback behavior rather than redesigning the
  response API.
