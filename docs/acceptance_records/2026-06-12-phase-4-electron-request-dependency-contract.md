# Phase 4 Electron Request Dependency Contract

Date: 2026-06-12

## Scope

- Added an Electron dependency contract test for deprecated `request` and
  `request-promise` usage.
- Verified those packages are not direct Electron package dependencies.
- Verified first-party Electron JavaScript does not require those packages.
- Added the dependency contract test to `npm test`.

## Commands

```bash
node --check test/electron_dependency_contract.test.js && node test/electron_dependency_contract.test.js
npm test
```

## Results

- Targeted Electron dependency contract syntax and unit tests passed.
- The Electron package test suite passed.

## Maintenance Coverage

- Future direct dependency additions of `request` or `request-promise` fail
  package-level tests.
- Future first-party `require('request')` or `require('request-promise')` usage
  fails package-level tests.

## Known Gaps

- `npm-shrinkwrap.json` may still contain transitive `request` through legacy
  tooling such as `electron-packager`.
- Removing transitive legacy packages remains part of the dedicated Electron
  dependency upgrade work.
