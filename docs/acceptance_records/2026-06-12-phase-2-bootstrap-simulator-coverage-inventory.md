# Phase 2 Acceptance Record: Bootstrap Simulator Coverage Inventory

Date: 2026-06-12

## Scope

This slice syncs the Phase 2 science workflow coverage inventory after the
simulator adapter seed determinism fix.

## Change

- Updated Bootstrap workflow coverage in `tools/run_science_regression_checks.py`
  to include `src/test/python/test/utils/test_stingray_compat.py`.
- Updated `docs/testing_acceptance_harness.md` so the Bootstrap matrix now
  distinguishes deterministic seeded simulation output from finite Bootstrap
  confidence output.
- Added a runner meta-test requiring Bootstrap workflow coverage to keep the
  simulator adapter test path and coverage note.

## Acceptance Criteria

- Bootstrap workflow coverage names the simulator adapter test file.
- The testing harness no longer implies the full Bootstrap confidence path is a
  deterministic golden regression.
- The science regression runner tests and full Phase 2/L4 aggregate pass.

## Validation

```bash
conda run -n dave-dev python -m pytest src/test/python/test/tools/test_run_science_regression_checks.py::test_bootstrap_workflow_inventory_includes_simulator_adapter_coverage src/test/python/test/tools/test_run_science_regression_checks.py::test_science_workflow_inventory_matches_testing_harness_matrix -q
# 2 passed in 0.13s

conda run -n dave-dev python tools/run_science_regression_checks.py
# runner: 19 passed in 0.09s
# model: 23 passed, 2 warnings in 16.46s
# utils: 124 passed, 113 warnings in 54.84s
# science regression checks passed
```

## Known Gaps

- Deterministic fitted Bootstrap confidence values remain future science-design
  work.
