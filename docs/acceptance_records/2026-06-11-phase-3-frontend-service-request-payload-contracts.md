# Phase 3 Frontend Service Request Payload Contracts

## Scope

- Added `request_payload` metadata to each declared frontend Service method
  contract.
- Classified current Service request payload forwarding as:
  - `form-data-argument`;
  - `query-object`;
  - `json-argument`;
  - `json-object-wrapper`;
  - `json-null`;
  - `internal-json-helper`;
  - `sse-none`.
- Added frontend contract tests that verify payload metadata is consistent with
  backend request contracts.
- Added frontend contract tests that parse `service.js` method bodies and verify
  the declared payload forwarding pattern.
- Preserved existing `service.js` and backend runtime behavior.

## Commands

```bash
python -m py_compile src/main/python/utils/endpoint_contracts.py src/test/python/test/api/test_frontend_contract.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_frontend_contract.py -q
conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py src/test/python/test/api/test_frontend_contract.py -q
conda run -n dave-dev python -m pytest src/test/python/test/api -q
git diff --check
```

Result:

- Frontend contract tests passed: 13 passed, 2 warnings.
- Endpoint plus frontend contract tests passed: 506 passed, 2 warnings.
- Full API test suite passed: 570 passed, 12 warnings.

## Contract Coverage

Frontend contract tests now fail when:

- a Service method has no declared request-payload contract;
- declared payload metadata is inconsistent with the backend request contract;
- `service.js` stops forwarding query fields, wrapped JSON fields, passthrough
  JSON payloads, null JSON bodies, form data, or SSE subscription setup as
  declared.

## Known Gaps

- These tests parse `service.js`; they do not execute browser JavaScript.
- UI panel code that assembles the `data` objects passed into passthrough
  Service methods still needs dedicated payload construction checks.
- This slice preserves legacy transport choices instead of redesigning them.
