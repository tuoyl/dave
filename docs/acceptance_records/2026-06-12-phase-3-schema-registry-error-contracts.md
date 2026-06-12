# Phase 3 Acceptance Record: Schema Registry Error Contracts

Date: 2026-06-12

## Scope

- Replaced bare `KeyError` failures for unknown JSON schema declarations with
  explicit maintainer-facing `ValueError` messages.
- Covered both field schema and cross-field schema registries.
- Preserved normal request validation behavior and response payload contracts.

## Validation

Commands run:

```bash
/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python -m pytest src/test/python/test/api/test_endpoint_contracts.py::test_require_json_field_schemas_reports_unknown_schema_names src/test/python/test/api/test_endpoint_contracts.py::test_require_json_cross_field_schemas_reports_unknown_schema_names src/test/python/test/api/test_endpoint_contracts.py::test_require_json_field_types_reports_invalid_type -q
/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python -m pytest src/test/python/test/api/test_endpoint_contracts.py -q
/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python -m py_compile src/main/python/utils/request_validation.py src/test/python/test/api/test_endpoint_contracts.py
/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python tools/run_api_contract_checks.py --python /Users/tuoyouli/anaconda3/envs/dave-dev/bin/python
```

Results:

- Targeted helper tests: `3 passed, 2 warnings`.
- Endpoint contracts: `786 passed, 2 warnings`.
- Python compile check passed.
- API contract harness passed:
  - `15 passed` for API runner tests.
  - `105 passed` for contract assertions.
  - `786 passed, 2 warnings` for endpoint contracts.
  - `59 passed, 2 warnings` for frontend contracts.
  - `50 passed, 14 warnings` for API route contracts.

## Acceptance

- Contract declaration mistakes now fail with explicit schema names and schema
  registry kind.
- Future endpoint contract expansion can detect misspelled schema registry keys
  without debugging a raw dictionary lookup failure.
