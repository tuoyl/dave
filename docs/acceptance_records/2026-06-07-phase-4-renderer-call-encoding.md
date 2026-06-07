# Phase 4 Renderer Call Encoding Slice

## Context

- Date: 2026-06-07
- Branch: `revive/refactor-foundation`
- Scope: Make Electron main-process calls into renderer functions safer and
  testable.

## Changes Made

- Added `normalizeRendererMessage` and `buildRendererFunctionCall` to
  `server_runtime.js`.
- Updated Electron main-process log, error, progress, connection-lost, and about
  calls to use JSON-encoded JavaScript arguments instead of hand-built quoted
  strings.
- Removed the old inline `escapeSpecialChars` function from `main.js`.
- Added Node tests for newline normalization, string encoding, numeric
  arguments, zero-argument calls, injected text escaping, and invalid renderer
  function names.

## Compatibility Impact

Affected workflows:

- Splash-page logging, errors, and progress messages.
- Main GUI connection-lost and about-dialog calls.

Behavior changed:

- Existing newline normalization is preserved.
- Renderer function arguments are now JSON encoded before being passed to
  `executeJavaScript`.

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

- This improves main-process string encoding but does not remove all
  `executeJavaScript` usage. A later frontend modernization slice should replace
  these ad hoc renderer function calls with explicit preload IPC methods.
