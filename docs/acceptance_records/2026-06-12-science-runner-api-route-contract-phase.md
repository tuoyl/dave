# Acceptance Record: 2026-06-12 science runner API route contract phase

## Scope

- Added `science-api-route-contracts` to the scientific regression aggregate
  runner.
- The scientific workflow inventory already references API route contracts for
  several workflows; the aggregate command now runs `test_server.py` directly so
  that inventory is exercised by `tools/run_science_regression_checks.py`.
- Added runner tests for the new phase and compile coverage.
- Updated `docs/testing_acceptance_harness.md` to list the new aggregate phase.
- No production backend, frontend, Electron, or scientific algorithm behavior
  changed.

## Commands

```bash
/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python -m pytest src/test/python/test/tools/test_run_science_regression_checks.py -q
/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python tools/run_science_regression_checks.py --list
/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python -m py_compile tools/run_science_regression_checks.py src/test/python/test/tools/test_run_science_regression_checks.py
/Users/tuoyouli/anaconda3/envs/dave-dev/bin/python tools/run_science_regression_checks.py --python /Users/tuoyouli/anaconda3/envs/dave-dev/bin/python
git diff --check
```

All commands passed.

## Scientific Coverage

- The aggregate scientific regression runner now includes Flask route contract
  tests for workflows that bridge engine outputs to GUI-facing API responses.
- The new phase runs the existing API route contract suite; it does not add new
  scientific fixture values.

## Known Gaps

- API route contracts remain a complement to, not a replacement for, direct
  workflow-specific scientific regression tests.
- Existing warnings from Stingray/HENDRICS and small fixture statistics remain
  visible in the test output.
