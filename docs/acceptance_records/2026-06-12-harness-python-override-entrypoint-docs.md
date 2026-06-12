# Acceptance Record: 2026-06-12 harness Python override entrypoint docs

## Scope

- Added explicit aggregate-runner `--python` override examples to
  `docs/README.md` and `AGENTS.md`.
- Updated tools documentation tests so the API contract and scientific
  regression override examples must stay visible in both maintainer entrypoint
  documents.
- No production backend, frontend, Electron, or scientific behavior changed.

## Commands

```bash
/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python -m pytest src/test/python/test/tools/test_run_api_contract_checks.py src/test/python/test/tools/test_run_science_regression_checks.py src/test/python/test/tools/test_maintenance_harness_docs.py -q
/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python -m py_compile src/test/python/test/tools/test_run_api_contract_checks.py src/test/python/test/tools/test_run_science_regression_checks.py
git diff --check
```

All commands passed.

## Scientific Coverage

- No scientific workflow code changed.
- This is maintenance harness documentation coverage for running aggregate
  Python checks with an explicit modern DAVE interpreter.

## Known Gaps

- This does not change runner behavior. It keeps the already-supported override
  visible to maintainers and agents that start from the top-level guide files.
