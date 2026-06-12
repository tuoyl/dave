# Phase 3 Nested Series Shape Contracts

## Scope

- Added `numeric_matrix_series` metadata for series whose `values` payload is a
  list of numeric rows.
- Added `numeric_value_object_series` metadata for series whose `values`
  payload is a list of objects shaped as `{"values": [...]}` with numeric
  inner values.
- Applied matrix contracts to `get_phaseogram` and the nested time-lag and
  coherence series in `get_cross_spectrum`.
- Applied value-object contracts to `power_by_time` in
  `get_dynamical_spectrum`.
- Added direct negative tests for invalid numeric matrix and numeric
  value-object payloads.
- Preserved the existing endpoint response shapes.

## Commands

```bash
python -m py_compile src/main/python/utils/endpoint_contracts.py src/test/python/test/api/contract_assertions.py src/test/python/test/api/test_contract_assertions.py src/test/python/test/api/test_endpoint_contracts.py src/test/python/test/api/test_server.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_contract_assertions.py -q
conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py -q
conda run -n dave-dev python -m pytest src/test/python/test/api -q
git diff --check
```

Result:

- Contract assertion helper tests passed: 11 passed.
- Endpoint contract tests passed: 493 passed, 2 warnings.
- Full API test suite passed: 558 passed, 12 warnings.

## Contract Coverage

Successful `series-list` responses now fail contract assertions when:

- a series declared in `numeric_matrix_series` contains a non-list row or a
  non-numeric value inside a row;
- a series declared in `numeric_value_object_series` contains a non-object row,
  an object with unexpected keys, a non-list nested `values` field, or a
  non-numeric nested value.

## Known Gaps

- Parameter dictionaries and fit/model result objects still need dedicated
  schema checks.
- Matrix contracts now validate rectangularity and can validate declared row
  counts. Scientific dimensions beyond declared row counts remain future work.
- Numeric checks still do not validate finiteness, tolerances, units, or
  monotonicity.
