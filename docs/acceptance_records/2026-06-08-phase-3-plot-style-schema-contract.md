# Phase 3 Plot Style Schema Contract Slice

## Scope

- Added `plot_style` schema validation for `get_plot_data.styles`.
- Required `styles.type` to be present.
- Validated `styles.type` as a non-empty string.
- Left additional frontend style keys unconstrained because `get_plot_data`
  currently only reads the `type` discriminator.
- Did not restrict `type` to current engine branches in this slice, preserving
  room for frontend-compatible style objects while still preventing missing or
  malformed discriminator fields.

## Commands

```bash
python -m py_compile src/main/python/server.py src/main/python/utils/request_validation.py src/main/python/utils/endpoint_contracts.py src/test/python/test/api/test_endpoint_contracts.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py -q
conda run -n dave-dev python -m pytest src/test/python/test/api -q
git diff --check
```

Result:

- Endpoint contract tests passed: 383 passed, 2 warnings.
- Full API test suite passed: 437 passed, 12 warnings.

## Contract Coverage

Invalid plot style payloads now return:

- `code`: `invalid_json_field_schema`
- `location`: `json`
- `fields`: `styles.type`
- `expected_type`: `style_item` or `string`

## Known Gaps

- This slice does not validate whether a style type is implemented by the
  plotting engine.
- This slice does not validate optional style fields such as labels or titles.
