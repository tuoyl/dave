# Phase 2 Excess Variance Adapter Slice

## Scope

- Moved Stingray `excess_variance` calls behind `utils.stingray_compat`.
- Removed the direct `excess_variance` import from `dave_engine.py`.
- Kept `dave_engine.py` responsible for light curve chunk orchestration and
  result payload shaping.
- Added focused adapter coverage for absolute excess variance and fractional
  RMS normalization.

## Commands

```bash
python -m py_compile src/main/python/utils/stingray_compat.py src/main/python/utils/dave_engine.py src/test/python/test/utils/test_stingray_compat.py
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_stingray_compat.py -q
conda run -n dave-dev python -m pytest src/test/python/test/api/test_server.py::test_get_lightcurve_for_local_events_file src/test/python/test/api/test_server.py::test_get_lightcurve_reports_invalid_source_file src/test/python/test/api/test_server.py::test_get_lightcurve_reports_invalid_numeric_field src/test/python/test/api/test_server.py::test_get_lightcurve_casts_payload_before_endpoint_call -q
conda run -n dave-dev python -m pytest src/test/python/test/api -q
git diff --check
```

Result:

- Adapter tests passed: 15 passed, 2 warnings.
- Lightcurve API regression tests passed: 4 passed, 3 warnings.
- Full API test suite passed: 88 passed, 12 warnings.

## Scientific Coverage

No scientific algorithm changed. Existing lightcurve API fixtures continue to
exercise variance result fields after moving Stingray excess-variance calls
behind the adapter boundary, while adapter tests cover the two normalizations
DAVE uses for lightcurve chunk metrics.

## Known Gaps

- `dave_engine.py` still imports `Lightcurve`, Stingray simulator, and Stingray
  modeling APIs directly. Continue migrating these one workflow at a time with
  fixture-backed regression tests.
