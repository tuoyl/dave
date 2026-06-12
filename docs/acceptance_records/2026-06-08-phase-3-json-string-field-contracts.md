# Phase 3 JSON String Field Contract Slice

## Scope

- Added top-level JSON string type validation for endpoint fields that are read
  as filenames, cache keys, mode names, normalization names, plot types, or
  publish messages.
- Covered optional background and GTI filename fields as strings while keeping
  the existing empty-string convention valid.
- Added JSON field type payload factories for:
  - `append_file_to_dataset`
  - `get_divided_lightcurve_ds`
  - `publish`
- Kept this slice to type validation only. It does not introduce enum checks,
  filesystem existence checks, or non-empty checks for fields where existing
  frontend calls intentionally use empty strings.

## Commands

```bash
python -m py_compile src/main/python/server.py src/main/python/utils/request_validation.py src/main/python/utils/endpoint_contracts.py src/test/python/test/api/api_fixture.py src/test/python/test/api/test_endpoint_contracts.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py -q
conda run -n dave-dev python -m pytest src/test/python/test/api -q
git diff --check
```

Result:

- Endpoint contract tests passed: 461 passed, 2 warnings.
- Full API test suite passed: 515 passed, 12 warnings.

## Contract Coverage

Invalid top-level string payloads now return:

- `code`: `invalid_json_field_type`
- `location`: `json`
- `fields`: the offending top-level string field
- `expected_type`: `string`

## Known Gaps

- This slice does not validate string enums such as PDS `norm`, PDS `type`,
  Lomb-Scargle normalization, or pulse-search mode.
- A later Phase 3 slice requires `append_file_to_dataset.filename` and
  `append_file_to_dataset.nextfile` to be non-empty strings.
- Other filename fields still are not validated for non-emptiness, filesystem
  existence, or allowed project/cache location.
