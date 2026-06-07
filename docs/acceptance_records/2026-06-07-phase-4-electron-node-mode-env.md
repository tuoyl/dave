# Phase 4 Electron Node Mode Environment Slice

## Context

- Date: 2026-06-07
- Branch: `revive/refactor-foundation`
- Scope: Prevent inherited agent or IDE environment from forcing Electron smoke
  runners into Node mode.

## Changes Made

- Added `test/electron_test_env.js` to build sanitized Electron child-process
  environments.
- Added `test/electron_test_env.test.js` to verify that
  `ELECTRON_RUN_AS_NODE` is removed without mutating the source environment.
- Updated `check-electron-runtime` and `smoke-preload` runners to use the
  sanitized environment.
- Added the helper test and preload smoke runner syntax check to default
  `npm test`.
- Updated the testing harness to document this environment cleanup requirement.

## Compatibility Impact

Affected workflows:

- Electron runtime diagnostics.
- Electron preload smoke tests.

Behavior changed:

- Electron smoke child processes no longer inherit `ELECTRON_RUN_AS_NODE` from
  the shell running the tests.
- No application runtime behavior changed.

## Tests And Checks

Commands run:

```bash
node --check src/main/js/electron/test/electron_test_env.js
node --check src/main/js/electron/test/electron_test_env.test.js
python -m json.tool src/main/js/electron/package.json
npm --prefix src/main/js/electron test
npm --prefix src/main/js/electron run check-electron-runtime
npm --prefix src/main/js/electron run smoke-preload
```

Results:

- Syntax checks: passed.
- `package.json` parsed successfully.
- Electron helper tests: `server_runtime tests passed`; `http_client tests passed`; `port_checker tests passed`; `electron_config tests passed`; `electron_test_env tests passed`.
- `check-electron-runtime`: passed.
- `smoke-preload`: passed.

## Residual Risk

- The current Electron dependency is still legacy and not locked by a
  reproducible npm lockfile. A later Phase 4 dependency slice should pin the
  supported Node/Electron pair and regenerate install metadata.
