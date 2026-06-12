# Phase 4 Acceptance Record: Electron Smoke Python Gate On Demand

Date: 2026-06-12
Branch: `revive/refactor-foundation`

## Scope

- Made the Electron Phase 4 aggregate smoke runner require a Python command only when the selected check list includes a check marked `usesPythonCommand`.
- The default `smoke-phase4` still requires `DAVE_PYTHON_COMMAND` or `PYTHON` because it includes `smoke-python-server`.
- Custom non-Python smoke subsets can now run through the aggregate runner without an unrelated Python-command prerequisite.
- Added unit coverage for `needsPythonCommand`, the Python-required failure path, and the non-Python subset success path.

## Files Changed

- `src/main/js/electron/test/electron_phase4_smoke_runner.js`
- `src/main/js/electron/test/electron_phase4_smoke_runner.test.js`

## Verification

```bash
node --check test/electron_phase4_smoke_runner.js && node --check test/electron_phase4_smoke_runner.test.js
```

Result: passed from `src/main/js/electron`.

```bash
node test/electron_phase4_smoke_runner.test.js
```

Result: `electron_phase4_smoke_runner tests passed`.

```bash
npm --prefix src/main/js/electron test
```

Result: passed.

- Electron runtime check: passed
- Server runtime tests: passed
- HTTP client tests: passed
- Port checker tests: passed
- Electron config tests: passed
- Electron test env tests: passed
- Phase 4 smoke runner tests: passed
- Preload bridge tests: passed
- Electron menu tests: passed
- Electron window options tests: passed
- Node runtime tests: passed

## Notes

- This preserves the documented default aggregate behavior while making targeted aggregate runs less brittle for agent and CI diagnostics.
