# Phase 3 Numeric Field Contract Coverage Slice

## Scope

- Added `NUMERIC_JSON_FIELDS` to document endpoint JSON fields parsed by the
  server as floats or integers.
- Added parameterized contract tests that set each declared numeric field to an
  invalid value and assert a structured `invalid_numeric_field` response.
- Added consistency checks that numeric fields belong to declared JSON
  contracts and have payload factories in the API test fixtures.
- Kept endpoint behavior unchanged; this slice strengthens typed-input
  contract coverage only.

## Commands

```bash
python -m py_compile src/main/python/utils/endpoint_contracts.py src/test/python/test/api/test_endpoint_contracts.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py -q
conda run -n dave-dev python -m pytest src/test/python/test/api -q
git diff --check
```

Result:

- Endpoint contract tests passed: 146 passed, 2 warnings.
- Full API test suite passed: 200 passed, 12 warnings.

## Contract Coverage

Every field declared in `NUMERIC_JSON_FIELDS` now verifies this structured
response shape on invalid numeric input:

- `code`: `invalid_numeric_field`
- `location`: `json`
- `fields`: the offending field
- `expected_type`: `float` or `integer`

## Known Gaps

- Array/object payload sub-shapes such as `axis`, `filters`, and model
  definitions are still mostly validated by downstream endpoint or engine
  behavior. Future Phase 3 slices should make those schemas explicit.
