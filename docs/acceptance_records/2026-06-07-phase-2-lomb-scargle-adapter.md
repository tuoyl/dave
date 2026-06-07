# Phase 2 Lomb-Scargle Adapter Slice

## Scope

- Moved Lomb-Scargle periodogram calculation behind `utils.stingray_compat`.
- Removed the direct Astropy `LombScargle` import from `dave_engine.py`.
- Kept the modern `astropy.timeseries` import path with a legacy
  `astropy.stats` fallback inside the adapter boundary.
- Added focused adapter coverage for the Lomb-Scargle helper.

## Commands

```bash
python -m py_compile src/main/python/utils/stingray_compat.py src/main/python/utils/dave_engine.py src/test/python/test/utils/test_stingray_compat.py
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_stingray_compat.py -q
conda run -n dave-dev python -m pytest src/test/python/test/api/test_server.py::test_get_lomb_scargle_results_for_local_events_file src/test/python/test/api/test_server.py::test_get_fit_lomb_scargle_result_for_local_events_file -q
conda run -n dave-dev python -m pytest src/test/python/test/api -q
git diff --check
```

Result:

- Adapter tests passed: 4 passed, 2 warnings.
- Lomb-Scargle API regression tests passed: 2 passed, 3 warnings.
- Full API test suite passed: 88 passed, 12 warnings.

## Scientific Coverage

No scientific algorithm changed. The existing Lomb-Scargle API fixture tests
continue to exercise the periodogram and fitted-period workflows after moving
Astropy version handling behind the adapter.

## Known Gaps

- `dave_engine.py` still imports additional Stingray and Astropy scientific
  APIs directly. Continue migrating one workflow at a time behind
  `utils.stingray_compat`, with focused regression coverage per workflow.
