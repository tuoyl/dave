# Phase 2 Simulator Adapter Slice

## Scope

- Moved Stingray `Simulator` construction and `simulate` invocation behind
  `utils.stingray_compat`.
- Removed the direct `stingray.simulator` import from `dave_engine.py`.
- Kept `dave_engine.py` responsible for bootstrap parameter derivation,
  simulated PDS construction, model fitting, and response payload shaping.
- Added focused adapter coverage for model-driven lightcurve simulation.

## Commands

```bash
python -m py_compile src/main/python/utils/stingray_compat.py src/main/python/utils/dave_engine.py src/test/python/test/utils/test_stingray_compat.py
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_stingray_compat.py -q
conda run -n dave-dev python -m pytest src/test/python/test/api/test_server.py::test_get_bootstrap_results_for_local_events_file -q
conda run -n dave-dev python -m pytest src/test/python/test/api -q
git diff --check
```

Result:

- Adapter tests passed: 16 passed, 2 warnings.
- Bootstrap API regression test passed: 1 passed, 2 warnings.
- Full API test suite passed: 88 passed, 12 warnings.

## Scientific Coverage

No scientific algorithm changed. Existing bootstrap API fixtures continue to
exercise simulated lightcurve generation, simulated PDS construction, and model
fitting after moving Stingray simulator construction behind the adapter
boundary.

## Known Gaps

- `dave_engine.py` still imports Stingray modeling APIs directly. Continue
  migrating modeling and parameter-estimation operations behind the adapter with
  fixture-backed regression tests.
