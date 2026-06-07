# Phase 3 Bulk Plot Config Schema Contract Slice

## Scope

- Added `plot_config_list` schema validation for `bulk_analisys.plotConfigs`.
- Required every plot config item to be an object with:
  - `id`
  - `class`
  - `dt`
  - `filters`
- Validated `id` and `class` as non-empty strings.
- Validated `dt` as a float-compatible value.
- Reused the existing `filter_list` schema for nested plot config filters.
- Kept unsupported plot classes as backend behavior, not request validation
  behavior, because the current bulk engine logs unsupported classes.

## Commands

```bash
python -m py_compile src/main/python/server.py src/main/python/utils/request_validation.py src/main/python/utils/endpoint_contracts.py src/test/python/test/api/test_endpoint_contracts.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py -q
conda run -n dave-dev python -m pytest src/test/python/test/api -q
git diff --check
```

Result:

- Endpoint contract tests passed: 365 passed, 2 warnings.
- Full API test suite passed: 419 passed, 12 warnings.

## Contract Coverage

Invalid plot config payloads now return:

- `code`: `invalid_json_field_schema`
- `location`: `json`
- `fields`: the offending path, such as `plotConfigs[0].dt`
- `expected_type`: `object`, `plot_config`, `string`, `float`, `list`, or the
  nested filter schema type

## Known Gaps

- This slice does not validate whether a plot class is implemented by bulk
  analysis.
- This slice does not validate plot-class-specific optional fields such as PDS
  normalization options.
- This slice does not change the legacy endpoint spelling `bulk_analisys`.
