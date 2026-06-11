# Phase 3 Frontend Service Callsite Inventory

## Scope

- Added an explicit inventory of first-party frontend Service method call
  counts to `test_frontend_contract.py`.
- Added a frontend contract test that scans first-party JavaScript outside
  `service.js` and requires the current `service.<method>` call counts to match
  the inventory.
- Captured the current 52 frontend Service call sites across workflow, timing,
  spectral, fitting, bulk analysis, upload, cache, config, and SSE workflows.
- Preserved frontend and backend runtime behavior.

## Commands

```bash
python -m py_compile src/test/python/test/api/test_frontend_contract.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_frontend_contract.py -q
conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py src/test/python/test/api/test_frontend_contract.py -q
conda run -n dave-dev python -m pytest src/test/python/test/api -q
git diff --check
```

Result:

- Frontend contract tests passed: 19 passed, 2 warnings.
- Endpoint plus frontend contract tests passed: 512 passed, 2 warnings.
- Full API test suite passed: 576 passed, 12 warnings.

## Contract Coverage

Frontend contract tests now fail when:

- a first-party frontend file adds or removes a Service call site without
  updating the inventory;
- a UI panel starts calling a new Service method without making that method part
  of the declared frontend API contract.

## Known Gaps

- These tests parse source files; they do not execute browser JavaScript.
- The inventory records method-level call counts, not the complete payload
  object shape at each call site.
- Dynamic method calls assembled from strings are not detected.
