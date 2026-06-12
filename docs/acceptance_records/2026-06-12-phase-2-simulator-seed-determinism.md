# Phase 2 Acceptance Record: Simulator Seed Determinism

Date: 2026-06-12

## Scope

This slice makes DAVE's Stingray simulator adapter honor integer seeds
deterministically with the currently selected Stingray version.

## Change

- Updated `simulate_lightcurve_from_model` in
  `src/main/python/utils/stingray_compat.py`.
- Current Stingray's Timmer-Koenig simulator path uses global `np.random`
  internally. The adapter now preserves the global NumPy random state, seeds it
  for integer `random_state` calls, runs the simulation, then restores the
  previous global state.
- Added adapter regressions for:
  - same integer seed produces identical simulated lightcurve counts;
  - seeded simulation does not mutate the caller's global NumPy random state.

## Acceptance Criteria

- The simulator adapter is deterministic for integer seeds.
- The adapter does not leak seeded simulation state into global NumPy random
  state.
- The full Phase 2/L4 science regression runner passes.

## Validation

```bash
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_stingray_compat.py::test_simulate_lightcurve_from_model_is_deterministic_for_seed src/test/python/test/utils/test_stingray_compat.py::test_simulate_lightcurve_from_model_preserves_global_random_state_for_seed -q
# 2 passed, 2 warnings in 7.84s

conda run -n dave-dev python -m py_compile src/main/python/utils/stingray_compat.py src/test/python/test/utils/test_stingray_compat.py
# passed

conda run -n dave-dev python tools/run_science_regression_checks.py
# runner: 18 passed in 0.09s
# model: 23 passed, 2 warnings in 16.00s
# utils: 124 passed, 113 warnings in 47.96s
# science regression checks passed
```

## Known Gaps

- This closes deterministic simulation at the adapter boundary only. Bootstrap
  confidence outputs still include fitting-path variability and remain a
  separate science-design slice. Bootstrap workflow inventory is synchronized in
  `2026-06-12-phase-2-bootstrap-simulator-coverage-inventory.md`.
