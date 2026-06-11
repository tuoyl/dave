# Phase 3 Request Validation Error Helper Migration

## Scope

- Migrated core parameterized request-validation tests to the shared
  `assert_error_response_contract` helper.
- Added a local `assert_request_validation_error` wrapper in
  `test_endpoint_contracts.py` so tests still assert exact messages, field
  lists, and `expected_type` values.
- Covered the common request-validation failure families:
  - missing query parameters;
  - missing JSON bodies;
  - non-object JSON bodies;
  - missing JSON fields;
  - missing form files;
  - invalid numeric fields;
  - invalid JSON field types;
  - generic invalid JSON field schemas.
- Preserved specialized schema tests as exact payload assertions for now.
- Did not change server request validation behavior.

## Commands

```bash
python -m py_compile src/test/python/test/api/test_endpoint_contracts.py src/test/python/test/api/contract_assertions.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py -q
conda run -n dave-dev python -m pytest src/test/python/test/api -q
git diff --check
```

Result:

- Endpoint contract tests passed: 493 passed, 2 warnings.
- Full API test suite passed: 567 passed, 12 warnings.

## Contract Coverage

The migrated tests now verify request-validation responses through the same
shared error contract helper used by endpoint and engine errors while retaining
exact endpoint-specific message and field checks.

## Known Gaps

- Specialized schema tests for axis, numeric ranges, filters, plot configs,
  model lists, priors, and server config still assert full payloads inline.
- Request-validation helper migration does not itself broaden validation rules;
  it only makes existing error shape checks share the same contract path.
