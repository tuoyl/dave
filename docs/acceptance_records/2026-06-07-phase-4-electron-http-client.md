# Phase 4 Electron HTTP Client Slice

## Context

- Date: 2026-06-07
- Branch: `revive/refactor-foundation`
- Scope: Replace deprecated Electron main-process HTTP dependencies.

## Changes Made

- Added `http_client.js` using Node's built-in `http` and `https` modules.
- Replaced `request-promise` usage in server connection polling.
- Replaced `request` usage in shutdown signaling.
- Removed `request` and `request-promise` from Electron dependencies.
- Extended `npm test` to run HTTP client tests.

## Compatibility Impact

Affected workflows:

- Electron connection retry checks against the Python Flask server.
- Electron shutdown request to `/shutdown`.

Behavior changed:

- Successful HTTP responses still resolve with the response body.
- Non-2xx responses now reject with `statusCode`, `response`, and `body`
  fields, which makes retry behavior explicit and testable.

## Tests And Checks

Commands run:

```bash
node --check src/main/js/electron/http_client.js
node --check src/main/js/electron/main.js
npm --prefix src/main/js/electron test
python -m json.tool src/main/js/electron/package.json
rg -n "request-promise|require\\('request|require\\(\"request|\\brequest\\(" src/main/js/electron
```

Results:

- Node syntax checks: passed.
- Electron runtime tests: `server_runtime tests passed`; `http_client tests passed`.
- `package.json` parsed successfully.
- Deprecated request dependency scan: no matches.

## Residual Risk

- This does not launch a full Electron window or verify renderer behavior.
- The legacy Electron version and old `menu` package remain for later Phase 4
  modernization slices.
