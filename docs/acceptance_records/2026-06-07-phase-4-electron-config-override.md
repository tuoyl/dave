# Phase 4 Electron Config Override Slice

## Context

- Date: 2026-06-07
- Branch: `revive/refactor-foundation`
- Scope: Add a safe temporary configuration entry point for Electron app smoke
  tests.

## Changes Made

- Added `ElectronConfig.getConfigPath`.
- Updated `main.js` to honor `DAVE_ELECTRON_CONFIG_PATH` when loading Electron
  configuration.
- Added Node tests for default config path behavior and environment override
  behavior.

## Compatibility Impact

Affected workflows:

- Electron startup configuration.
- Future smoke tests that need a temporary port and disabled launch mode.

Behavior changed:

- Default startup still reads `src/main/js/electron/config.js`.
- When `DAVE_ELECTRON_CONFIG_PATH` is set, Electron loads that config file
  instead. Relative configured paths are still resolved against the Electron
  app directory.

## Tests And Checks

Commands run:

```bash
node --check src/main/js/electron/electron_config.js
node --check src/main/js/electron/main.js
npm --prefix src/main/js/electron test
npm --prefix src/main/js/electron run check-electron-runtime
npm --prefix src/main/js/electron run smoke-preload
```

Results:

- Node syntax checks: passed.
- Electron helper tests: `server_runtime tests passed`; `http_client tests passed`; `port_checker tests passed`; `electron_config tests passed`; `electron_test_env tests passed`.
- `check-electron-runtime`: passed.
- `smoke-preload`: passed.

## Residual Risk

- This only adds the configuration override. The next slice should use it in a
  real Electron app startup smoke test against a controlled local HTTP server.
