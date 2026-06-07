# Phase 3 Phaseogram Binary Params Schema Contract Slice

## Scope

- Added `numeric_triple` schema validation for optional numeric arrays.
- Declared `get_phaseogram.binary_params` as an optional list field.
- Validated `binary_params` as exactly three float-compatible values:
  - orbital period
  - projected semi-major axis
  - reference epoch
- Preserved existing behavior when `binary_params` is absent.

## Commands

```bash
python -m py_compile src/main/python/server.py src/main/python/utils/request_validation.py src/main/python/utils/endpoint_contracts.py src/test/python/test/api/test_endpoint_contracts.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py -q
conda run -n dave-dev python -m pytest src/test/python/test/api -q
git diff --check
```

Result:

- Endpoint contract tests passed: 368 passed, 2 warnings.
- Full API test suite passed: 422 passed, 12 warnings.

## Contract Coverage

Invalid phaseogram binary-parameter payloads now return:

- `code`: `invalid_json_field_schema`
- `location`: `json`
- `fields`: the offending path, such as `binary_params[2]`
- `expected_type`: `numeric_triple` or `float`

## Known Gaps

- This slice does not validate domain constraints such as positive orbital
  period or physically meaningful ranges.
- This slice does not change the legacy array shape to a named object shape,
  because the current frontend and backend both use positional values.
