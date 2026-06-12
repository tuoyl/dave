# Phase 3 API Runner Doc Sync

Date: 2026-06-12

## Scope

- Documented the current `tools/run_api_contract_checks.py --list` aggregate
  phase names in the L3 testing harness.
- Added a runner unit test that requires each aggregate phase name to appear in
  `docs/testing_acceptance_harness.md`.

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
- This keeps the Phase 3 maintenance entrypoint and documented aggregate phases
  synchronized for future endpoint and frontend refactors.

## Known Gaps

- This checks documentation of aggregate phase names only. It does not document
  every individual pytest assertion inside those phases.
