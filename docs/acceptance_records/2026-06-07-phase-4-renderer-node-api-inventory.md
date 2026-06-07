# Phase 4 Renderer Node API Inventory Slice

## Context

- Date: 2026-06-07
- Branch: `revive/refactor-foundation`
- Scope: Inventory renderer-side Electron API usage before disabling Node
  integration.

## Changes Made

- Added frontend contract coverage for first-party renderer Node/Electron API
  usage.
- Excluded vendored `static/scripts/external` files from the scan.
- Locked the current known usage list:
  - splash page IPC send;
  - main page IPC send;
  - clipboard access in `common.js`.
- Updated the testing harness to include the renderer API inventory check.

## Compatibility Impact

Affected workflows:

- Future Electron renderer hardening and preload migration.

Behavior changed:

- No runtime behavior changed. This is a test and harness slice.
- The test confirms that Node integration cannot be disabled yet without first
  moving IPC and clipboard access behind a preload bridge.

## Tests And Checks

Commands run:

```bash
python -m py_compile src/test/python/test/api/test_frontend_contract.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_frontend_contract.py -q
node --check src/main/js/electron/main.js
npm --prefix src/main/js/electron test
conda run -n dave-dev python -m pytest src/test/python/test/api -q
```

Results:

- Frontend contract tests: 6 passed, 2 warnings in 10.94s.
- Node syntax check: passed.
- Electron runtime tests: `server_runtime tests passed`; `http_client tests passed`; `port_checker tests passed`; `electron_config tests passed`.
- API tests: 86 passed, 12 warnings in 62.26s.

## Residual Risk

- Node integration remains enabled. The next hardening step is to migrate
  clipboard and IPC usage to a preload API, then disable direct renderer access
  to Electron modules.
