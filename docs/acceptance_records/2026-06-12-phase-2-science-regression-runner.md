# Phase 2 Acceptance Record: Science Regression Runner

Date: 2026-06-12

## Scope

Phase 2/L4 scientific regression checks were previously described in the testing
harness, but the long-term `src/test/python/test/science` target package does
not exist yet. This slice adds a current aggregate runner so agents and
maintainers can run the science-facing model, reader, engine, filter, and
Stingray adapter checks through one stable command.

## Change

- Added `tools/run_science_regression_checks.py`.
- Added `src/test/python/test/tools/test_run_science_regression_checks.py`.
- Documented the new aggregate command in:
  - `AGENTS.md`;
  - `docs/README.md`;
  - `docs/testing_acceptance_harness.md`.

The runner currently executes these phases:

- `compile-science-regressions`
- `science-runner-tests`
- `model-regressions`
- `utils-regressions`

## Acceptance Criteria

- The runner lists its phases without executing them.
- The runner self-tests cover phase ordering, dynamic science test discovery,
  compile-path construction, failure short-circuiting, and documentation sync.
- The aggregate runner compiles the current scientific helper modules and runs
  the current model and utils regression shards.

## Validation

```bash
conda run -n dave-dev python tools/run_science_regression_checks.py --list
# compile-science-regressions
# science-runner-tests
# model-regressions
# utils-regressions

conda run -n dave-dev python -m py_compile tools/run_science_regression_checks.py src/test/python/test/tools/test_run_science_regression_checks.py
# passed

conda run -n dave-dev python -m pytest src/test/python/test/tools/test_run_science_regression_checks.py -q
# 12 passed

conda run -n dave-dev python tools/run_science_regression_checks.py
# science-runner-tests: 12 passed
# model-regressions: 23 passed, 2 warnings
# utils-regressions: 50 passed, 7 warnings
```

Warnings were the existing optional `numba`, HENDRICS NetCDF fallback, Stingray
time sorting, and HENDRICS FITS lightcurve warnings.

## Known Gaps

- The long-term `src/test/python/test/science` package has not been split out
  yet. The runner intentionally maps L4 to the current `model` and `utils`
  shards until the test tree is reorganized.
