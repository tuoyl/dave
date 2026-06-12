# Phase 3 Append Nonempty Filename Contract

## Scope

- Added `non_empty_string` JSON schema validation for
  `/append_file_to_dataset`:
  - `filename`;
  - `nextfile`.
- Reuses the existing parameterized JSON field schema contract tests.
- Keeps optional background and GTI filename fields on other endpoints
  unchanged because the frontend intentionally sends empty strings there.
- Did not change the engine append boundary.

## Commands

```bash
conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py::test_json_contracts_reject_invalid_field_schemas[append_file_to_dataset-filename-non_empty_string] src/test/python/test/api/test_endpoint_contracts.py::test_json_contracts_reject_invalid_field_schemas[append_file_to_dataset-nextfile-non_empty_string] src/test/python/test/api/test_endpoint_contracts.py::test_json_contracts_reject_blank_non_empty_strings[append_file_to_dataset-filename-non_empty_string] src/test/python/test/api/test_endpoint_contracts.py::test_json_contracts_reject_blank_non_empty_strings[append_file_to_dataset-nextfile-non_empty_string] -q
```

Result:

- Focused append non-empty filename schema tests passed.
- API contract aggregate passed.

## Contract Coverage

The append endpoint now rejects empty or blank required filename/cache-key
fields as structured JSON schema errors before reaching the endpoint/engine
logic.

## Known Gaps

- This does not validate that append filenames exist, are uploaded, are readable
  FITS files, or refer to allowed cache keys. Those remain endpoint and engine
  checks.
