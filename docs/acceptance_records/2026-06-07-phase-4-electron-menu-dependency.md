# Phase 4 Electron Menu Dependency Slice

## Context

- Date: 2026-06-07
- Branch: `revive/refactor-foundation`
- Scope: Remove unused Electron menu dependency.

## Changes Made

- Removed the unused `require("menu")` import from `main.js`.
- Removed the legacy `menu` package from Electron dependencies.
- Kept the existing application menu behavior through `electron.Menu`.

## Compatibility Impact

Affected workflows:

- Electron menu preparation in the main process.

Behavior changed:

- No behavior change expected. The removed package was assigned to `Menu` but
  never used.

## Tests And Checks

Commands run:

```bash
node --check src/main/js/electron/main.js
npm --prefix src/main/js/electron test
python -m json.tool src/main/js/electron/package.json
rg -n "require\\(\"menu\"\\)|\\\"menu\\\"\\s*:" src/main/js/electron
```

Results:

- Node syntax check: passed.
- Electron runtime tests: `server_runtime tests passed`; `http_client tests passed`; `port_checker tests passed`; `electron_config tests passed`.
- `package.json` parsed successfully.
- `menu` dependency scan: no matches.

## Residual Risk

- Full Electron menu behavior still needs GUI smoke coverage in a later Phase 4
  test.
