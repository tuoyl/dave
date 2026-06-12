# Acceptance Record: 2026-06-12 Phase 3 schema negative fixture drift guard

## Scope

- Added an API contract meta-test that requires every declared
  `JSON_FIELD_SCHEMAS` schema kind to have a supported invalid-value fixture in
  `test_endpoint_contracts.py`.
- This guards future endpoint-contract additions: adding a new schema kind now
  requires adding a negative fixture so the generic invalid-schema route tests
  stay meaningful.
- No production backend, frontend, or scientific behavior changed.

## Commands

```bash
/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python -m pytest src/test/python/test/api/test_endpoint_contracts.py -q
/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python tools/run_api_contract_checks.py --python /Users/tuoyouli/anaconda3/envs/dave-dev/bin/python
```

Both commands passed.

The default `python` on this machine is Python 3.7.10 with pytest 6.2.5 and
fails the project `pyproject.toml` pytest minimum-version gate. The passing
checks above used the `dave-dev` environment: Python 3.11.14 with pytest 9.0.3.

## Scientific Coverage

- No scientific workflow code changed.
- This is Phase 3 API contract harness coverage for request validation schema
  metadata.

## Known Gaps

- The meta-test checks that every declared schema kind has a generic negative
  fixture. It does not replace the deeper schema-specific route tests for
  nested objects, numeric bounds, model/prior alignment, or sampling semantics.
