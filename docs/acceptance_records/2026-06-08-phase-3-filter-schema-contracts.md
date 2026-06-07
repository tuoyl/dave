# Phase 3 Filter Schema Contract Slice

## Scope

- Extended `JSON_FIELD_SCHEMAS` with `filter_list` for all endpoint payloads
  that accept `filters`, `filters1`, or `filters2`.
- Added conservative validation for filter items:
  - empty filter arrays remain valid;
  - each item must be an object;
  - each item must contain `table`, `column`, `from`, and `to`;
  - `table`, `column`, `source`, and `replaceColumn` must be strings when
    present;
  - `from` and `to` must be numeric values or numeric strings.
- Kept dataset-specific validation out of the HTTP contract layer; table and
  column existence still belong to dataset/schema handling.

## Commands

```bash
python -m py_compile src/main/python/server.py src/main/python/utils/request_validation.py src/main/python/utils/endpoint_contracts.py src/test/python/test/api/test_endpoint_contracts.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py -q
conda run -n dave-dev python -m pytest src/test/python/test/api -q
git diff --check
```

Result:

- Endpoint contract tests passed: 319 passed, 2 warnings.
- Full API test suite passed: 373 passed, 12 warnings.

## Contract Coverage

Invalid filter sub-structures now return:

- `code`: `invalid_json_field_schema`
- `location`: `json`
- `fields`: the offending filter path, such as `filters[0].to`
- `expected_type`: `object`, `filter_item`, `string`, or `float`

## Known Gaps

- This slice does not validate semantic filter constraints such as `from <= to`,
  table/column existence, color filter cardinality, or mandatory filter source
  matching. Those require dataset-aware validation and should be covered in a
  later endpoint or engine boundary slice.
