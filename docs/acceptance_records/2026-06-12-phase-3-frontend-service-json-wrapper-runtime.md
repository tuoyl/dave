# Phase 3 Frontend Service JSON Wrapper Runtime Coverage

Date: 2026-06-12

## Scope

- Extended the Node VM `service.js` runtime harness to execute every public
  JSON request wrapper that forwards caller-supplied payload data.
- Verified that each wrapper sends the expected backend endpoint URL, preserves
  JSON POST transport, forwards the callback, and serializes the expected
  payload.
- Covered `request_intermediate_files`, `set_config`, and `clear_cache` in the
  same runtime test so wrapped object and null payloads stay guarded.
- Did not change frontend runtime behavior.

## Commands

```bash
node src/main/js/electron/test/frontend_service_runtime.test.js
npm --prefix src/main/js/electron test -- --runInBand
conda run -n dave-dev python -m pytest src/test/python/test/api/test_frontend_contract.py -q
git diff --check
```

## Results

- Frontend Service runtime harness passed.
- Electron default test runner passed.
- Frontend static contract tests passed.
- Whitespace validation passed.

## Maintenance Coverage

- `frontend_service_runtime.test.js` now executes all current transparent
  JSON-argument Service wrappers instead of only checking them through static
  source parsing.
- Runtime coverage now fails when a wrapper drifts to a wrong endpoint, stops
  using JSON POST, drops the callback, changes the wrapped file-list payload,
  or sends a non-null `clear_cache` body.

## Known Gaps

- The runtime harness still uses controlled Node VM globals. Browser-backed
  workflow coverage remains under the Electron renderer smoke and future
  Phase 5 GUI workflow tests.
- Exact scientific payload key construction remains covered by tab panel,
  plot factory, and frontend payload contract tests because most transparent
  wrappers intentionally forward caller-built request objects.
