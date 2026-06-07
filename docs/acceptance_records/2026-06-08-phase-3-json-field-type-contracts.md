# Phase 3 JSON Field Type Contract Coverage Slice

## Scope

- Added `JSON_FIELD_TYPES` to document required JSON fields that must be arrays
  or objects before endpoint logic runs.
- Added centralized `require_json_field_types` validation and applied it through
  `require_route_json` so every declared endpoint uses the same structured
  error response.
- Added parameterized contract tests that send the wrong container type for
  every declared field and assert the `invalid_json_field_type` response.
- Updated existing lightcurve request-validation tests to use payload fixtures
  that satisfy the new top-level field type contract.

## Commands

```bash
python -m py_compile src/main/python/server.py src/main/python/utils/request_validation.py src/main/python/utils/endpoint_contracts.py src/test/python/test/api/test_endpoint_contracts.py src/test/python/test/api/test_server.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py -q
conda run -n dave-dev python -m pytest src/test/python/test/api -q
git diff --check
```

Result:

- Endpoint contract tests passed: 206 passed, 2 warnings.
- Full API test suite passed: 260 passed, 12 warnings.

## Contract Coverage

Every field declared in `JSON_FIELD_TYPES` now verifies this structured response
shape on invalid top-level field type:

- `code`: `invalid_json_field_type`
- `location`: `json`
- `fields`: the offending field
- `expected_type`: `list` or `object`

## Known Gaps

- This slice validates only top-level JSON container types. Item-level schemas
  for filters, axes, models, frequency ranges, energy ranges, and bulk analysis
  plot configs remain a future Phase 3 schema-hardening task.
