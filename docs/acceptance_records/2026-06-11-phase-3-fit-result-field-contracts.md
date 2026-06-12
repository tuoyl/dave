# Phase 3 Fit Result Field Contracts

## Scope

- Added fit-result metadata for required parameter fields:
  `index`, `name`, `opt`, and `err`.
- Added fit-result metadata for numeric parameter fields and string parameter
  fields.
- Added endpoint-specific required statistic fields for power spectrum and
  Lomb-Scargle fit results.
- Strengthened the shared fit-result assertion helper to validate parameter
  object shape and numeric statistic values.
- Added direct negative tests for missing parameter fields and non-numeric
  statistics.
- Preserved support for additional legacy fields by requiring minimum fields
  rather than exact object equality.

## Commands

```bash
python -m py_compile src/main/python/utils/endpoint_contracts.py src/test/python/test/api/contract_assertions.py src/test/python/test/api/test_contract_assertions.py src/test/python/test/api/test_endpoint_contracts.py src/test/python/test/api/test_server.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_contract_assertions.py -q
conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py -q
conda run -n dave-dev python -m pytest src/test/python/test/api -q
git diff --check
```

Result:

- Contract assertion helper tests passed: 13 passed.
- Endpoint contract tests passed: 493 passed, 2 warnings.
- Full API test suite passed: 560 passed, 12 warnings.

## Contract Coverage

Fit-result responses now fail contract assertions when:

- fit parameter rows are not objects;
- fit parameter rows are missing required fields;
- declared numeric parameter fields are not numeric;
- declared string parameter fields are not strings;
- fit statistics are missing required endpoint-specific fields;
- declared statistic fields are not numeric.
- declared statistic fields, including optional statistic fields, are not
  finite.

## Known Gaps

- Fit parameter contracts validate the legacy optional `fixed` flag as a
  boolean, and reject unexpected parameter fields. Priors and request-side prior
  alignment are tracked by dedicated Phase 3 prior-contract records.
- Parameter bounds, units, statistic ranges, and scientific tolerances remain
  future contract or science-design work.
- Bootstrap parameter-error dictionaries were closed by
  `2026-06-12-phase-3-bootstrap-parameter-error-positive-contract.md`.
