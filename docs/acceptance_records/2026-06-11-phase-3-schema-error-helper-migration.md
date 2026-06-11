# Phase 3 Schema Error Helper Migration

## Scope

- Added `assert_invalid_json_schema` in `test_endpoint_contracts.py` as a
  narrow wrapper around the shared `assert_error_response_contract` helper.
- Migrated specialized JSON schema error tests away from repeated inline
  payload equality checks.
- Covered specialized schema validation families for:
  - axis items;
  - numeric pairs, triples, and lists;
  - enum values;
  - filter objects;
  - light curve option objects;
  - plot config and plot style objects;
  - model objects;
  - prior objects;
  - sampling parameters;
  - server config values.
- Preserved exact `field_path` and `expected_type` checks in every migrated
  test.
- Did not change production request-validation behavior.

## Commands

```bash
python -m py_compile src/test/python/test/api/test_endpoint_contracts.py src/test/python/test/api/contract_assertions.py
rg -n "assert response\\.status_code == 400|assert payload == \\{|\\\"code\\\": \\\"invalid_json_field_schema\\\"" src/test/python/test/api/test_endpoint_contracts.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py -q
conda run -n dave-dev python -m pytest src/test/python/test/api -q
git diff --check
```

Result:

- No legacy inline 400-payload shape assertions remain in
  `test_endpoint_contracts.py`.
- Endpoint contract tests passed: 493 passed, 2 warnings.
- Full API test suite passed: 567 passed, 12 warnings.

## Contract Coverage

All endpoint request-validation error tests in `test_endpoint_contracts.py` now
exercise the shared error-response contract path while retaining precise checks
for endpoint-specific error messages, fields, and expected types.

## Known Gaps

- This slice does not add new validation cases; it consolidates existing error
  shape assertions.
- Remaining request-validation behavior work should focus on new payload cases,
  frontend payload construction, and scientifically meaningful boundary values.
