# Phase 2 Pulse Statistics Adapter Slice

## Scope

- Moved pulse-search detection level calculation behind `utils.stingray_compat`.
- Moved Astropy Poisson confidence interval calculation behind
  `utils.stingray_compat`.
- Removed direct `z2_n_detection_level` and `poisson_conf_interval` imports from
  `dave_engine.py`.
- Kept the modern Stingray stats import path with the legacy pulsar fallback
  inside the adapter boundary.
- Added focused adapter coverage for both statistics helpers.

## Commands

```bash
python -m py_compile src/main/python/utils/stingray_compat.py src/main/python/utils/dave_engine.py src/test/python/test/utils/test_stingray_compat.py
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_stingray_compat.py -q
conda run -n dave-dev python -m pytest src/test/python/test/api/test_server.py::test_get_pulse_search_for_local_events_file src/test/python/test/api/test_server.py::test_get_phaseogram_for_local_events_file -q
conda run -n dave-dev python -m pytest src/test/python/test/api -q
git diff --check
```

Result:

- Adapter tests passed: 6 passed, 2 warnings.
- Pulse-search and phaseogram API regression tests passed: 2 passed, 3 warnings.
- Full API test suite passed: 88 passed, 12 warnings.

## Scientific Coverage

No scientific algorithm changed. The existing pulse-search and phaseogram API
fixture tests continue to exercise the detection threshold and Poisson error
paths after moving version handling behind the adapter.

## Known Gaps

- Pulse search functions such as `z_n_search`, `epoch_folding_search`,
  `phaseogram`, and `search_best_peaks` are still imported directly by
  `dave_engine.py`. They should move behind the adapter as a separate workflow
  slice with API fixture regression tests.
