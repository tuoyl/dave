# Phase 3 File List Schema Contract Slice

## Scope

- Added `string_list` schema validation for endpoint payloads that carry file
  lists:
  - `get_intermediate_files.filepaths`
  - `bulk_analisys.filenames`
- Added string type validation and non-empty schema validation for
  `bulk_analisys.outdir`.
- Kept empty file lists valid where existing API fixtures already use them.
- Kept filesystem existence checks in endpoint/helper code; this slice only
  validates request JSON shape.

## Commands

```bash
python -m py_compile src/main/python/server.py src/main/python/utils/request_validation.py src/main/python/utils/endpoint_contracts.py src/test/python/test/api/test_endpoint_contracts.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py -q
conda run -n dave-dev python -m pytest src/test/python/test/api -q
git diff --check
```

Result:

- Endpoint contract tests passed: 361 passed, 2 warnings.
- Full API test suite passed: 415 passed, 12 warnings.

## Contract Coverage

Invalid file-list payloads now return:

- `code`: `invalid_json_field_schema`
- `location`: `json`
- `fields`: the offending path, such as `filenames[0]`
- `expected_type`: `string` or `non_empty_string`

## Known Gaps

- `bulk_analisys.plotConfigs` still needs a dedicated item schema contract.
- This slice does not validate whether file paths exist or are inside an
  allowed project directory.
