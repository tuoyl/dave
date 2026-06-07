# Phase 3 Frontend Route Contract Slice

## Context

- Date: 2026-06-07
- Branch: `revive/refactor-foundation`
- Scope: API contract coverage between `service.js` and Flask routes.

## Changes Made

- Added `src/test/python/test/api/test_frontend_contract.py`.
- The test reads `src/main/resources/static/scripts/service.js`, extracts
  frontend endpoint names from `make_ajax_call`, `$.get`, upload URL, and
  `EventSource` usage, then verifies each one is registered in Flask.

## Scientific Impact

Affected workflows:

- None. This is a test-only contract guard.

Behavior changed:

- No runtime behavior changed.

## Tests And Checks

Commands run:

```bash
conda run -n dave-dev python -m pytest src/test/python/test/api -q
conda run -n dave-dev python -m pytest src/test/python -q
```

Results:

- API tests: `11 passed, 3 warnings`
- Full Python suite: `52 passed, 11 warnings`

## Residual Risk

- This only validates that endpoint names exist. Per-endpoint required fields,
  HTTP methods, response fields, and structured error payloads still need
  endpoint-specific tests.
