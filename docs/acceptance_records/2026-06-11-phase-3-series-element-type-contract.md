# Phase 3 Series Element Type Contract Slice

## Scope

- Added `numeric_series` and `string_series` success-contract metadata for
  `get_power_density_spectrum` and `get_lomb_scargle_results`.
- Strengthened shared `series-list` response assertions so declared numeric
  series must contain numeric `values`.
- Required non-empty `error_values` on declared numeric series to contain
  numeric values.
- Required declared string series to contain string `values`.
- Added direct negative tests for numeric `values`, numeric `error_values`,
  and string `values` contract failures.
- Kept this slice limited to simple PDS and Lomb-Scargle series. Matrix,
  nested, and time-lag style payloads remain out of scope for this step.

## Commands

```bash
python -m py_compile src/main/python/utils/endpoint_contracts.py src/test/python/test/api/contract_assertions.py src/test/python/test/api/test_contract_assertions.py src/test/python/test/api/test_endpoint_contracts.py src/test/python/test/api/test_server.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_contract_assertions.py -q
conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py -q
conda run -n dave-dev python -m pytest src/test/python/test/api -q
git diff --check
```

Result:

- Contract assertion helper tests passed: 9 passed.
- Endpoint contract tests passed: 493 passed, 2 warnings.
- Full API test suite passed: 556 passed, 12 warnings.

## Contract Coverage

Successful `series-list` responses now fail contract assertions when:

- a series declared in `numeric_series` contains a non-numeric value;
- a non-empty `error_values` list on a declared numeric series contains a
  non-numeric value;
- a series declared in `string_series` contains a non-string value.

## Known Gaps

- Later Phase 3 records expanded this initial slice to cover nested numeric
  value objects, matrix payloads, Phaseogram dimensions, scalar series,
  parameter-error objects, and numeric finiteness for declared values and
  `error_values`.
- Physical units, scientifically meaningful ranges, and tolerance checks remain
  future contract or science-design work.
