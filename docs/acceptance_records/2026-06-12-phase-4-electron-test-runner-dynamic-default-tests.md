# Phase 4 Electron Test Runner Dynamic Default Tests

Date: 2026-06-12

## Scope

- Changed `test/electron_test_runner.js` so default executable tests are
  discovered from current non-smoke `test/*.test.js` files.
- Kept GUI and process-level smoke tests out of default `npm test`; they remain
  under the dedicated Phase 4 smoke commands.
- Added runner tests for default test discovery, smoke exclusion, and command
  construction from the discovered default list.
- Updated package contract tests and acceptance documentation to describe the
  dynamic default execution behavior.

## Commands

```bash
node --check test/electron_test_runner.js
node --check test/electron_test_runner.test.js && node test/electron_test_runner.test.js
node --check test/electron_package_test_contract.test.js && node test/electron_package_test_contract.test.js
npm test
git diff --check
```

## Results

- Electron test runner tests passed.
- Package contract tests passed.
- The Electron package test suite passed through dynamically discovered default
  tests.
- Whitespace validation passed.

## Scientific Coverage

- No scientific behavior changed.
- This improves Phase 4 test infrastructure by making newly-added non-smoke
  Electron test files execute by default without editing a runner list.

## Known Gaps

- Full GUI smoke tests remain separate from default `npm test`.
