# Phase 4 Process Output Parser Slice

## Context

- Date: 2026-06-07
- Branch: `revive/refactor-foundation`
- Scope: Make Electron Python/env process output parsing testable.

## Changes Made

- Added `splitProcessOutputMessages` and `parseProcessOutput` to
  `server_runtime.js`.
- Updated `main.js` to dispatch parsed process-output events instead of parsing
  stdout inline.
- Added Node tests for newline splitting, literal `\n` splitting, normal log
  output, `@PROGRESS@` messages, and `@ERROR@` messages.

## Compatibility Impact

Affected workflows:

- Electron display of Python server stdout.
- Electron display of environment setup progress and errors.

Behavior changed:

- The existing message protocol is preserved.
- The implicit global loop variable from inline stdout parsing is removed.

## Tests And Checks

Commands run:

```bash
node --check src/main/js/electron/server_runtime.js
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

- This tests stdout parsing and event classification only. It does not launch
  the full Python server from the Electron app.
