# Phase 3 Endpoint Field Contracts Slice

## Context

- Date: 2026-06-07
- Branch: `revive/refactor-foundation`
- Scope: Centralized endpoint required-field contracts and route validation
  tests.

## Changes Made

- Added `utils/endpoint_contracts.py` as the single source of declared request
  fields for Flask endpoints.
- Updated `server.py` routes to load required JSON/query fields by endpoint
  name instead of embedding field lists inside each route function.
- Added parameterized API contract tests for every declared JSON and query
  endpoint.
- Expanded frontend contract tests so `service.js` endpoints must be both
  registered Flask routes and declared request contracts.

## Scientific Impact

Affected workflows:

- None. This change only moves route request contracts into a shared declaration
  and tests validation failures.

Behavior changed:

- No successful response shape or scientific calculation behavior changed.
- Missing-field validation remains HTTP `400` with a JSON `error` payload.

## Tests And Checks

Commands run:

```bash
conda run -n dave-dev python -m pytest src/test/python/test/api -q
conda run -n dave-dev python -m pytest src/test/python -q
```

Results:

- API tests: `42 passed, 3 warnings`
- Full Python suite: `83 passed, 8 warnings`

## Residual Risk

- Contracts currently cover required field names and missing-field error shapes.
  Per-endpoint successful response payload schemas are still future Phase 3 work.
- Multipart upload is declared but still uses the legacy endpoint-level error
  behavior for missing files.
