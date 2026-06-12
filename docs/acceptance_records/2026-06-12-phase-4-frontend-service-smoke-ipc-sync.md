# Phase 4 Frontend Service Smoke IPC Sync

## Scope

- Extended `src/main/js/electron/test/preload_bridge.test.js` so it reads
  `test/frontend_service_renderer_smoke_main.js`.
- Extracts every `frontend-service-smoke-*` IPC event used by the renderer
  smoke and requires each event to be allowed by `preload_bridge.js`.
- Preserves the existing preload smoke IPC event synchronization check.
- Did not change production IPC behavior.

## Commands

```bash
node src/main/js/electron/test/preload_bridge.test.js
npm --prefix src/main/js/electron test -- --runInBand
```

Result:

- Focused preload bridge test passed.
- Electron default test runner passed.

## Contract Coverage

Future changes to frontend Service renderer smoke IPC event names now fail the
default Electron test suite unless the preload bridge allowlist is updated in
the same slice.

## Known Gaps

- This is a static synchronization guard. The real renderer smoke remains
  covered by `npm --prefix src/main/js/electron run smoke-frontend-service`.
