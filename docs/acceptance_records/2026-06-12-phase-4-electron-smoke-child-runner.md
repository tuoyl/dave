# Phase 4 Electron Smoke Child Runner

## Scope

- Added `src/main/js/electron/test/electron_smoke_child_runner.js` as a shared
  helper for Electron smoke scripts that launch a hidden Electron main file.
- Refactored `smoke-preload` and `smoke-frontend-service` wrappers to use the
  shared helper.
- Added unit coverage for:
  - Electron binary path construction;
  - missing Electron binary diagnostics;
  - spawn command, main script, cwd, and env propagation;
  - success output and timer cleanup;
  - failure output collection;
  - timeout kill and exit behavior.
- Preserved the existing smoke commands and runtime behavior.

## Commands

```bash
node src/main/js/electron/test/electron_smoke_child_runner.test.js
npm --prefix src/main/js/electron run smoke-preload
npm --prefix src/main/js/electron run smoke-frontend-service
```

Result:

- Shared smoke child runner tests passed.
- Preload smoke passed.
- Frontend Service renderer smoke passed.

## Contract Coverage

Future renderer smoke wrappers can reuse one tested child-process harness instead
of duplicating timeout, output capture, missing-binary, and exit handling.

## Known Gaps

- This helper currently covers smoke scripts that run a standalone Electron main
  file. Full app smoke tests with temporary servers still keep their custom
  orchestration.
