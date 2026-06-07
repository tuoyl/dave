# Phase 3 Server Config Schema Contract Slice

## Scope

- Added `server_config` schema validation for `set_config.CONFIG`.
- Required the server-consumed config keys:
  - `IS_LOCAL_SERVER`
  - `LOG_TO_SERVER_ENABLED`
  - `LOG_LEVEL`
  - `MAX_PLOT_POINTS`
  - `TIME_COLUMN`
  - `EVENTS_STRING`
  - `GTI_STRING`
  - `FRACEXP_LIMIT`
  - `SERVER_DATA_PRECISION`
- Validated booleans for server toggle fields.
- Validated integer-compatible and float-compatible numeric fields before
  `CONFIG.set_config` mutates process-wide state.
- Validated required string fields as non-empty strings.
- Preserved extra GUI config keys by only validating the keys the Python server
  currently reads.

## Commands

```bash
python -m py_compile src/main/python/server.py src/main/python/utils/request_validation.py src/main/python/utils/endpoint_contracts.py src/test/python/test/api/test_endpoint_contracts.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py -q
conda run -n dave-dev python -m pytest src/test/python/test/api -q
git diff --check
```

Result:

- Endpoint contract tests passed: 372 passed, 2 warnings.
- Full API test suite passed: 426 passed, 12 warnings.

## Contract Coverage

Invalid server config payloads now return:

- `code`: `invalid_json_field_schema`
- `location`: `json`
- `fields`: the offending path, such as `CONFIG.MAX_PLOT_POINTS`
- `expected_type`: `config_item`, `boolean`, `integer`, `float`, or `string`

## Known Gaps

- This slice does not validate semantic ranges such as positive
  `MAX_PLOT_POINTS` or `FRACEXP_LIMIT` between 0 and 1.
- This slice does not redesign `CONFIG.set_config`; it only prevents malformed
  request shapes before mutation.
