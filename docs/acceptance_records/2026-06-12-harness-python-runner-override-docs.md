# Acceptance Record: 2026-06-12 harness Python runner override docs

## Scope

- Documented the `--python` override for the Phase 3 API contract runner and
  Phase 2/L4 scientific regression runner.
- Added tools documentation tests so the explicit modern-interpreter examples
  stay visible in `docs/testing_acceptance_harness.md`.
- No production backend, frontend, Electron, or scientific behavior changed.

## Commands

```bash
/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python -m pytest src/test/python/test/tools/test_run_api_contract_checks.py src/test/python/test/tools/test_run_science_regression_checks.py src/test/python/test/tools/test_maintenance_harness_docs.py -q
/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python tools/run_api_contract_checks.py --list
/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python tools/run_science_regression_checks.py --list
git diff --check
```

All commands passed.

## Scientific Coverage

- No scientific workflow code changed.
- This improves maintainability of the scientific regression and API contract
  harnesses on machines whose default `python` is legacy or otherwise fails the
  project pytest version gate.

## Known Gaps

- This does not change the default continuous-maintenance command list. Agents
  still need to substitute the documented `--python` override when the host
  default interpreter is not the maintained DAVE development environment.
