# Phase 3 Axis And Range Schema Contract Slice

## Scope

- Added `JSON_FIELD_SCHEMAS` for shared JSON sub-structures used by API
  endpoints.
- Added structured validation for:
  - `axis_list`: non-empty arrays of `{table, column}` objects;
  - `axis_pair`: exactly two axis objects;
  - `numeric_pair`: exactly two numeric values.
- Applied the schema validation after required-field and top-level field-type
  checks in `require_route_json`.
- Added contract tests for invalid schema shapes, missing axis item keys, and
  invalid numeric range values.

## Commands

```bash
python -m py_compile src/main/python/server.py src/main/python/utils/request_validation.py src/main/python/utils/endpoint_contracts.py src/test/python/test/api/test_endpoint_contracts.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py -q
conda run -n dave-dev python -m pytest src/test/python/test/api -q
git diff --check
```

Result:

- Endpoint contract tests passed: 265 passed, 2 warnings.
- Full API test suite passed: 319 passed, 12 warnings.

## Contract Coverage

Invalid `axis` and range sub-structures now return:

- `code`: `invalid_json_field_schema`
- `location`: `json`
- `fields`: the offending field path, such as `axis[0].column`
- `expected_type`: `axis_list`, `axis_pair`, `numeric_pair`, `axis_item`, or
  `float`

## Known Gaps

- Filter definitions, model definitions, bulk plot config items, server config
  values, and optional fitting parameter objects still need explicit schema
  contracts in later Phase 3 slices.
