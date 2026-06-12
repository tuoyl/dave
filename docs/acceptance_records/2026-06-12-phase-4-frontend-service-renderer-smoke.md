# Phase 4 Frontend Service Renderer Smoke

## Scope

- Added `smoke-frontend-service` as a Phase 4 smoke check.
- The smoke launches Electron with a hidden `BrowserWindow`, loads the legacy
  `service.js` script inside the renderer, and injects controlled jQuery,
  `EventSource`, `isNull`, and `log` globals.
- Verifies representative Service browser-runtime behavior for:
  - `make_ajax_call` URL and success/error callback wiring;
  - upload form URL and progress callback registration;
  - dataset-schema GET payload, error callback, and params forwarding;
  - dataset-header GET callback reuse;
  - append-file JSON payload, error callback, and params forwarding;
  - RMF apply GET payload plus callback reuse;
  - JSON request wrapper endpoint, callback, and payload forwarding;
  - SSE message forwarding.
- Added IPC bridge allowlist entries used only by the smoke.
- A later preload bridge meta-test reads the renderer smoke main file and keeps
  those IPC event names synchronized with the allowlist.
- Added the smoke to `package.json`, the Phase 4 aggregate smoke runner, and
  the testing acceptance harness.
- Did not change production frontend or backend behavior.

## Commands

```bash
npm --prefix src/main/js/electron run smoke-frontend-service
npm --prefix src/main/js/electron test -- --runInBand
```

Result:

- Frontend Service renderer smoke passed.
- Electron default test runner passed.
- API contract aggregate passed.

## Contract Coverage

This gives the Service callback contract a real Electron renderer smoke path in
addition to the static Python source checks and the Node VM unit harness.
The JSON wrapper coverage was expanded in
`2026-06-12-phase-4-frontend-service-renderer-json-wrappers.md`.
Additional query/object wrapper coverage was expanded in
`2026-06-12-phase-4-frontend-service-renderer-wrapper-completion.md`.

## Known Gaps

- The smoke uses controlled jQuery/EventSource globals; it does not drive the
  full DAVE DOM or real upload controls.
- Complete workflow-level GUI coverage remains future Phase 5 work.
