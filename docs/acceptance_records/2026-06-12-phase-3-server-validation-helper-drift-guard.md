# Phase 3 Server Validation Helper Drift Guard

## Context

- Date: 2026-06-12
- Branch: `revive/refactor-foundation`
- Scope: Prevent server route request-validation tests from drifting away from
  the shared error-response contract helper.

## Changes Made

- Added `test_server_request_validation_tests_use_shared_error_helper` to
  `test_endpoint_contracts.py`.
- The meta-test scans the explicit server route request-validation tests in
  `test_server.py` and requires them to call `assert_request_validation_error`.
- Updated the original shared-error-response acceptance record so its resolved
  request-validation helper gap points at the new guard.

## Compatibility Impact

Affected workflows:

- Phase 3 API contract tests.
- Server request-validation test maintenance.

Behavior changed:

- Runtime behavior is unchanged.
- Future edits that replace the covered server route validation tests with
  inline payload assertions now fail the API contract harness.

## Tests And Checks

Commands run:

```bash
conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py::test_server_request_validation_tests_use_shared_error_helper -q
conda run -n dave-dev python tools/run_api_contract_checks.py
```

Results:

- Focused helper-drift guard: 1 passed, 2 warnings.
- Full API contract runner passed, including:
  - 14 API runner tests;
  - 105 contract assertion tests;
  - 762 endpoint contract tests;
  - 59 frontend contract tests;
  - 49 API route contract tests.

## Known Gaps

- This guards the current server route request-validation tests listed in
  `SERVER_REQUEST_VALIDATION_TESTS`. New route-level validation tests should be
  added to that list when they are intended to share the same helper contract.
