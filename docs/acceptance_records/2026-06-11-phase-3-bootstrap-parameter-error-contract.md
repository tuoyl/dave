# Phase 3 Bootstrap Parameter Error Contract

## Scope

- Added `parameter_error_object_series` metadata for
  `get_bootstrap_results.parameter_errors`.
- Strengthened shared `series-list` assertions so bootstrap parameter-error
  rows must be objects containing `index`, `name`, and `err`.
- Required bootstrap parameter-error `index` values to be numeric, `name`
  values to be strings, and `err` values to be lists of numbers.
- Added a direct negative helper test for invalid parameter-error objects.
- Preserved compatibility with additional legacy fields by requiring minimum
  fields rather than exact object equality.

## Commands

```bash
python -m py_compile src/main/python/utils/endpoint_contracts.py src/test/python/test/api/contract_assertions.py src/test/python/test/api/test_contract_assertions.py src/test/python/test/api/test_endpoint_contracts.py src/test/python/test/api/test_server.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_contract_assertions.py -q
conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py -q
conda run -n dave-dev python -m pytest src/test/python/test/api -q
git diff --check
```

Result:

- Contract assertion helper tests passed: 14 passed.
- Endpoint contract tests passed: 493 passed, 2 warnings.
- Full API test suite passed: 561 passed, 12 warnings.

## Contract Coverage

Bootstrap responses now fail contract assertions when:

- a parameter-error row is not an object;
- a parameter-error row lacks `index`, `name`, or `err`;
- `index` is not numeric;
- `name` is not a string;
- `err` is not a list of numeric values.

## Known Gaps

- The contract does not validate bootstrap sample count, confidence intervals,
  or statistical tolerances.
- The contract does not validate optional parameter metadata fields.
