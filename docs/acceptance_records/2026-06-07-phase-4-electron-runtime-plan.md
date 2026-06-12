# Phase 4 Electron Runtime Plan Slice

## Context

- Date: 2026-06-07
- Branch: `revive/refactor-foundation`
- Scope: Testable Electron Python-server startup planning.

## Changes Made

- Added `server_runtime.js` with pure helpers for:
  - parsing the Python server port from `python.url`;
  - expanding `$HOME` in configured paths;
  - deriving the Python log directory from the configured log file path;
  - building the server launch plan for Python, environment-script, and
    disabled modes.
- Updated `main.js` to use the launch plan instead of parsing
  `config.pythonUrl.split(":")[2]` inline.
- Added `npm test` for Electron runtime helper tests.
- Added Node tests that run without starting Electron and without requiring
  `node_modules`.

## Compatibility Impact

Affected workflows:

- Electron startup path that launches or connects to the Python server.

Behavior changed:

- Default Python launch arguments remain compatible with the previous behavior:
  `python <server.py> /tmp .. <port> PY_ENV` for the default
  `/tmp/flaskserver.log` config.
- Log directory now derives from `logsPath` instead of being hard-coded to
  `/tmp`, which makes non-default log paths testable.

## Tests And Checks

Commands run:

```bash
node --version
node --check src/main/js/electron/server_runtime.js
node --check src/main/js/electron/main.js
npm --prefix src/main/js/electron test
python -m json.tool src/main/js/electron/package.json
```

Results:

- Node version: v7.9.0.
- Node syntax checks: passed.
- Electron runtime tests: `server_runtime tests passed`.
- `package.json` parsed successfully.

## Residual Risk

- This slice itself does not launch Electron or the GUI. Later Phase 4 slices
  added real Electron startup, retry-limit, shutdown, and port-conflict smoke
  coverage; see `2026-06-07-phase-4-electron-port-conflict-smoke.md` and
  `2026-06-07-phase-4-electron-python-server-smoke.md`.
- Full browser UI controls for file selection and plot interaction remain
  future Phase 4 work.
- The deprecated `request` and `request-promise` dependencies are still present.
