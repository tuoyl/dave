# Phase 4 Electron Test Runner Default Contract

Date: 2026-06-12

## Scope

- Added a package contract assertion that every non-smoke Electron `.test.js`
  file is executed by the default Electron test runner.
- Kept windowed GUI smoke tests separate from default `npm test` while ensuring
  newly-added unit and contract tests cannot be syntax-checked only.

## Commands

```bash
node --check test/electron_package_test_contract.test.js
node test/electron_package_test_contract.test.js
node --check test/electron_test_runner.test.js && node test/electron_test_runner.test.js
npm test
git diff --check
```

## Results

- Package contract tests passed.
- Electron test runner tests passed.
- The Electron package test suite passed through the runner.
- Whitespace validation passed.

## Scientific Coverage

- No scientific behavior changed.
- This strengthens Phase 4 test infrastructure by preventing future Electron
  unit or contract tests from being omitted from default execution.

## Known Gaps

- The contract intentionally excludes GUI smoke tests. Those remain under the
  dedicated Phase 4 smoke commands.
