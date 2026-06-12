# Phase 4 Electron Package Test Contract

Date: 2026-06-12

## Scope

- Added an Electron package test contract for `npm test` syntax coverage.
- Required every first-party Electron `.js` file outside `node_modules` to be
  covered by a `node --check` command in `package.json`.
- Added missing syntax checks for Electron test helpers.
- Later expanded the same package contract to guard Electron build scripts:
  `build-linux` and `build-darwin` must use `electron-packager`, target the
  expected platform, keep pruning/overwrite flags, point at existing static icon
  assets, and write artifacts under the repository `build` directory.

## Commands

```bash
node --check test/electron_package_test_contract.test.js && node test/electron_package_test_contract.test.js
npm test
```

## Results

- Targeted package test contract syntax and unit tests passed.
- The Electron package test suite passed.

## Maintenance Coverage

- Future Electron JavaScript files fail package-level tests until they are
  added to the `npm test` syntax-check sequence.
- Helper scripts used by smoke tests are checked even when the smoke tests are
  not executed directly by default `npm test`.
- Release build scripts now fail the default Electron test suite if a future
  edit drops the packager dependency, changes platform targets accidentally, or
  points at missing icon assets.

## Known Gaps

- This contract checks syntax coverage, not runtime execution coverage.
- Electron smoke tests that require a GUI/runtime path remain explicit Phase 4
  smoke commands.
- The build script checks do not run `electron-packager` or launch packaged
  artifacts; platform package launch remains release-phase validation.
