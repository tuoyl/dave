# Phase 1/3 Request Validation Slice

## Context

- Date: 2026-06-07
- Branch: `revive/refactor-foundation`
- Scope: Flask route request parsing and API contract tests.

## Changes Made

- Added `utils/request_validation.py` for required query parameters, required
  JSON object fields, and numeric field conversion.
- Updated `server.py` routes to use explicit request validation before calling
  `DaveEndpoint`.
- Updated HTTP error handling so validation failures return JSON with the
  original HTTP status code.
- Extended API tests for the root route, missing query parameters, missing JSON
  bodies, missing JSON fields, invalid numeric fields, and validated endpoint
  argument passing.

## Scientific Impact

Affected workflows:

- None. This change only affects Flask request validation and error reporting.

Behavior changed:

- Missing or malformed route inputs now return HTTP `400` with a JSON `error`
  payload instead of relying on implicit Flask/Werkzeug exceptions.
- Existing successful endpoint URLs and frontend parameter names are unchanged.
- Existing invalid file/cache-key behavior remains a legacy `200` response with
  a JSON `error` payload from `DaveEndpoint.common_error`.

## Tests And Checks

Commands run:

```bash
conda run -n dave-dev python -m pytest src/test/python/test/api -q
conda run -n dave-dev python -m pytest src/test/python -q
```

Results:

- API tests: `10 passed, 3 warnings`
- Full Python suite: `51 passed, 11 warnings`

Known warnings:

- `numba` is not installed in the development environment.
- HENDRICS NetCDF support is unavailable, so pickle format is used.
- Some fixture event times are sorted by Stingray during load.
- Existing FITS light curve, ResourceWarning, and deprecated Stingray `lcN`
  warnings remain.

## Residual Risk

- `create_app()` still returns the module-level Flask app; a fully isolated app
  factory remains future Phase 1 work.
- Success responses are still mostly manual `json.dumps` strings from
  `DaveEndpoint`; converting them to consistent Flask JSON responses remains
  future endpoint-contract work.
- Error payload status codes are now explicit for validation failures, but
  legacy scientific/file errors have not yet been migrated to structured status
  codes.
