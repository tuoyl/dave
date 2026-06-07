# Phase 3 JSON Body Contract Coverage Slice

## Scope

- Added parameterized contract tests for missing JSON bodies across every
  endpoint declared in `JSON_REQUIRED_FIELDS`.
- Added parameterized contract tests for non-object JSON bodies across every
  endpoint declared in `JSON_REQUIRED_FIELDS`.
- Kept existing endpoint behavior unchanged; this slice strengthens contract
  coverage only.

## Commands

```bash
python -m py_compile src/test/python/test/api/test_endpoint_contracts.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py -q
conda run -n dave-dev python -m pytest src/test/python/test/api -q
git diff --check
```

Result:

- Endpoint contract tests passed: 83 passed, 2 warnings.
- Full API test suite passed: 137 passed, 12 warnings.

## Contract Coverage

Every JSON endpoint now verifies these request-validation shapes:

- Missing body: `code=expected_json_body`, `location=body`
- Non-object JSON body: `code=expected_json_object`, `location=body`

## Known Gaps

- Numeric validation is still covered by representative endpoint tests. Future
  slices should expand typed-field validation without changing legacy payload
  shapes.
