# Phase 4 Electron Build Script Contract

## Scope

- Extended `src/main/js/electron/test/electron_package_test_contract.test.js`
  with release-build script checks.
- Verifies `build-linux` and `build-darwin`:
  - invoke `electron-packager`;
  - package `.` as `DAVEApp`;
  - keep expected `--platform`, `--arch=x64`, `--prune=true`, and `--overwrite`
    options;
  - point to existing static icon assets;
  - write artifacts to `../../../../build`.
- Verifies `electron-packager` remains declared as a package dependency.
- A later package contract also verifies the L6 release build commands remain
  documented in `docs/testing_acceptance_harness.md`.
- Did not run packaging or change production runtime behavior.

## Commands

```bash
node src/main/js/electron/test/electron_package_test_contract.test.js
npm --prefix src/main/js/electron test -- --runInBand
```

Result:

- Targeted Electron package test contract passed.
- Electron default test runner passed.

## Contract Coverage

The Electron default test suite now catches accidental drift in release build
entrypoints before platform packaging work begins.

## Known Gaps

- This is a static build-script contract. It does not build or launch packaged
  artifacts.
- Platform-specific release validation remains Phase 6 work.
