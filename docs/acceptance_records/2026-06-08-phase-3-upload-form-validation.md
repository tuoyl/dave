# Phase 3 Upload Form Validation Contract Slice

## Scope

- Added request-layer validation for required multipart file fields.
- Routed `/upload` through `require_form_files` before calling the endpoint
  layer.
- Declared the `missing_form_file` request-validation error contract.
- Added parameterized contract coverage for endpoints in
  `FORM_REQUIRED_FIELDS`.
- Preserved the existing successful upload response shape.

## Commands

```bash
python -m py_compile src/main/python/server.py src/main/python/utils/request_validation.py src/main/python/utils/endpoint_contracts.py src/test/python/test/api/test_endpoint_contracts.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py -q
conda run -n dave-dev python -m pytest src/test/python/test/api/test_server.py::test_upload_route_stores_file_and_returns_uploaded_filenames -q
conda run -n dave-dev python -m pytest src/test/python/test/api -q
git diff --check
```

Result:

- Endpoint contract tests passed: 35 passed, 2 warnings.
- Upload success-path regression test passed: 1 passed, 2 warnings.
- Full API test suite passed: 89 passed, 12 warnings.

## Contract Coverage

Missing multipart file input now returns a structured 400 response with:

- `code`: `missing_form_file`
- `location`: `form`
- `fields`: missing form file field names

## Known Gaps

- Request body shape tests still focus mostly on required keys and numeric
  casting. Continue adding malformed JSON/object and type-specific validation
  tests endpoint by endpoint.
