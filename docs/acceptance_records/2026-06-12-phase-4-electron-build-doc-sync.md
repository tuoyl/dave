# Phase 4 Electron Build Doc Sync

## Scope

- Extended `src/main/js/electron/test/electron_package_test_contract.test.js`
  so Electron package tests read `docs/testing_acceptance_harness.md`.
- Requires the L6 release-check section to document:
  - `npm --prefix src/main/js/electron run build-linux`;
  - `npm --prefix src/main/js/electron run build-darwin`.
- Preserves the existing build script contract for `electron-packager` options
  and icon paths.
- Did not change packaging behavior.

## Commands

```bash
node src/main/js/electron/test/electron_package_test_contract.test.js
npm --prefix src/main/js/electron test -- --runInBand
```

Result:

- Targeted Electron package test contract passed.
- Electron default test runner passed.

## Contract Coverage

Release build entrypoint changes now fail the default Electron test suite unless
the testing acceptance harness is updated in the same slice.

## Known Gaps

- This synchronizes documentation with package scripts. It does not build or
  launch release artifacts.
