# Phase 4 Preload Smoke Event Sync

## Context

- Date: 2026-06-12
- Branch: `revive/refactor-foundation`
- Scope: Keep the real Electron preload smoke harness synchronized with the
  preload bridge IPC allowlist.

## Changes Made

- Added a `preload_bridge.test.js` meta-test that reads
  `test/preload_smoke_main.js`, extracts all `preload-smoke-*` IPC event names,
  and requires each event to be allowed by `preload_bridge.js`.
- Updated the original preload bridge acceptance record so it points at the
  later real Electron preload smoke harness instead of listing that smoke
  coverage as future work.

## Compatibility Impact

Affected workflows:

- Phase 4 preload bridge tests.
- Electron preload smoke harness maintenance.

Behavior changed:

- Runtime behavior is unchanged.
- Future changes to preload smoke IPC event names now fail `npm test` unless
  the bridge allowlist is updated at the same time.

## Tests And Checks

Commands run:

```bash
node src/main/js/electron/test/preload_bridge.test.js
npm --prefix src/main/js/electron test -- --runInBand
```

Results:

- Focused preload bridge test: `preload_bridge tests passed`.
- Full Electron default test runner: `electron test runner passed`.

## Known Gaps

- This does not run the windowed `smoke-preload` command. That still requires a
  usable Electron runtime and GUI-capable host environment.
