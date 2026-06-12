# Phase 2 Acceptance Record: Science Workflow Coverage Inventory

Date: 2026-06-12

## Scope

The L4 scientific workflow matrix in `docs/testing_acceptance_harness.md`
listed the workflows DAVE must protect during refactoring, but the current
science regression runner did not expose which test files protect each
workflow. This slice adds a machine-checked workflow coverage inventory to the
Phase 2/L4 runner.

## Change

- Added `SCIENCE_WORKFLOW_COVERAGE` to
  `tools/run_science_regression_checks.py`.
- Added `--list-workflows` to print the current workflow coverage inventory
  without running tests.
- Extended `src/test/python/test/tools/test_run_science_regression_checks.py`
  to verify:
  - the inventory exactly matches the workflow names in the testing harness
    matrix;
  - every referenced test file exists;
  - referenced files are either current model/utils science tests or the known
    API route contract file used for workflows that still lack deeper L4 numeric
    coverage;
  - `--list-workflows` prints the inventory without executing checks.
- Documented `--list-workflows` in `docs/testing_acceptance_harness.md`.

## Acceptance Criteria

- Maintainers can list current scientific workflow coverage from the repo root.
- Adding, removing, or renaming a workflow in the testing harness requires an
  inventory update.
- The full Phase 2/L4 science regression runner still passes.

## Validation

```bash
conda run -n dave-dev python -m pytest src/test/python/test/tools/test_run_science_regression_checks.py -q
# 18 passed

conda run -n dave-dev python tools/run_science_regression_checks.py --list
# compile-science-regressions
# science-runner-tests
# model-regressions
# utils-regressions

conda run -n dave-dev python tools/run_science_regression_checks.py --list-workflows
# printed 19 workflow coverage entries matching the Scientific Workflow Matrix

conda run -n dave-dev python tools/run_science_regression_checks.py
# science-runner-tests: 18 passed
# model-regressions: 23 passed, 2 warnings
# utils-regressions: 50 passed, 7 warnings
```

Warnings were the existing optional `numba`, HENDRICS NetCDF fallback, Stingray
time sorting, and HENDRICS FITS lightcurve warnings.

## Known Gaps

- Some workflows, especially RMS spectrum, bootstrap, and RMF mapping, are still
  covered at API-contract level rather than by dedicated L4 numeric/golden
  tests. The inventory makes that debt visible so later Phase 2 slices can add
  deeper fixture-based checks workflow by workflow.
