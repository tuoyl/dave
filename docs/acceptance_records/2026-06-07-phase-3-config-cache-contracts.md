# Phase 3 Config And Cache Contract Slice

## Context

- Date: 2026-06-07
- Branch: `revive/refactor-foundation`
- Scope: Success response contracts for non-scientific Service endpoints.

## Changes Made

- Added a reusable API test helper for frontend-style server config payloads.
- Added a `/set_config` success route test that verifies:
  - legacy plain-text summary response;
  - type conversion of numeric config fields;
  - server-side `CONFIG` updates;
  - automatic restoration of global config state after the test.
- Registered success response metadata for:
  - `set_config`
  - `clear_cache`
- Updated response contract metadata tests to include plain-text response
  markers.

## Scientific Impact

Affected workflows:

- None. The slice covers GUI/server configuration plumbing and cache clearing.

Behavior changed:

- No runtime behavior changed.

## Tests And Checks

Commands run:

```bash
python -m py_compile src/main/python/utils/endpoint_contracts.py src/test/python/test/api/api_fixture.py src/test/python/test/api/test_server.py src/test/python/test/api/test_endpoint_contracts.py
git diff --check
conda run -n dave-dev python -m pytest src/test/python/test/api -q
conda run -n dave-dev python -m pytest src/test/python -q
```

Results:

- API tests: `58 passed, 3 warnings`
- Full Python suite: `99 passed, 7 warnings`

## Residual Risk

- `set_config` still returns a legacy plain-text summary. This is now
  documented by contract, but future API cleanup should migrate it only after
  the frontend response handling is covered.
