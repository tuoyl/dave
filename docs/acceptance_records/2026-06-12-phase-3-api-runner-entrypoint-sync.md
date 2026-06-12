# Phase 3 API Runner Entrypoint Sync

Date: 2026-06-12

## Scope

- Added an API contract runner unit test requiring the aggregate Phase 3 command
  to stay documented in both `AGENTS.md` and `docs/README.md`.
- The protected command is `python tools/run_api_contract_checks.py`.

## Commands

```bash
python -m py_compile src/test/python/test/tools/test_run_api_contract_checks.py
conda run -n dave-dev python -m pytest src/test/python/test/tools/test_run_api_contract_checks.py -q
conda run -n dave-dev python tools/run_api_contract_checks.py
```

## Results

- Targeted API contract runner tests passed.
- Aggregate API contract harness passed.

## Scientific Coverage

- No scientific behavior changed.
- This protects the Phase 3 maintenance entrypoint used before endpoint and
  frontend contract refactors.

## Known Gaps

- This is a documentation synchronization guard. It does not add new endpoint
  or scientific workflow coverage.
