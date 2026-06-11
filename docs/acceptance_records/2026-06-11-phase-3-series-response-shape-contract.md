# Phase 3 Series Response Shape Contract Slice

## Scope

- Strengthened shared success-response assertions for `series-list` contracts.
- Required ordinary series `values` payloads to be lists.
- Required non-empty `error_values` arrays to match the corresponding
  `values` length.
- Preserved the existing empty-list `error_values` convention used by legacy
  plot and Lomb-Scargle responses to mean no explicit error column.
- Added `scalar_series` success-contract metadata for RMS endpoints where
  `auto_white_noise` is intentionally returned as a scalar numeric value.
- Split fit-result assertion handling so fit statistics can remain a dict while
  ordinary series-list payloads get stricter checks.
- Added direct negative tests for the contract assertion helper.

## Commands

```bash
python -m py_compile src/main/python/utils/endpoint_contracts.py src/test/python/test/api/contract_assertions.py src/test/python/test/api/test_contract_assertions.py src/test/python/test/api/test_endpoint_contracts.py src/test/python/test/api/test_server.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_contract_assertions.py -q
conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py -q
conda run -n dave-dev python -m pytest src/test/python/test/api -q
git diff --check
```

Result:

- Contract assertion helper tests passed: 6 passed.
- Endpoint contract tests passed: 493 passed, 2 warnings.
- Full API test suite passed: 553 passed, 12 warnings.

## Contract Coverage

Successful `series-list` responses now fail contract assertions when:

- `values` is not a list for ordinary series;
- non-empty `error_values` is not the same length as `values`;
- a scalar `values` payload appears without being declared in
  `scalar_series`.

## Known Gaps

- This slice still does not validate element-level numeric/string types for
  every series payload.
- This slice does not rename or reshape legacy scalar series such as
  `auto_white_noise`; it documents and tests the existing shape.
