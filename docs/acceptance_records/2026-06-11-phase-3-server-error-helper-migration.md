# Phase 3 Server Error Helper Migration

## Scope

- Added `assert_request_validation_error` to `test_server.py` as a local wrapper
  around the shared `assert_error_response_contract` helper.
- Migrated remaining request-validation error assertions in `test_server.py` to
  the shared helper path.
- Preserved exact checks for:
  - missing dataset-schema query parameter;
  - missing JSON body;
  - non-object JSON body;
  - missing plot-data JSON fields;
  - invalid numeric light curve `dt`.
- Did not change server request-validation behavior.

## Commands

```bash
python -m py_compile src/test/python/test/api/test_server.py src/test/python/test/api/contract_assertions.py
rg -n "assert response\\.status_code == 400|assert payload == \\{|\\\"code\\\": \\\"expected_json|\\\"code\\\": \\\"missing_|\\\"code\\\": \\\"invalid_\"" src/test/python/test/api/test_server.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_server.py -q
conda run -n dave-dev python -m pytest src/test/python/test/api -q
git diff --check
```

Result:

- No legacy inline request-validation 400-payload assertions remain in
  `test_server.py`.
- Server API tests passed: 47 passed, 12 warnings.
- Full API test suite passed: 567 passed, 12 warnings.

## Contract Coverage

Both endpoint-contract tests and server-route tests now use the shared
error-response contract helper for request-validation, endpoint, and engine
error payload shapes.

## Known Gaps

- This slice only consolidates existing tests; it does not add new negative
  request cases.
- Frontend payload construction checks were added in later Phase 3 slices for
  fit, pulsar/phaseogram, AGN, and Service wrapper forwarding contracts.
- Additional boundary-value validation cases remain future Phase 3 work.
