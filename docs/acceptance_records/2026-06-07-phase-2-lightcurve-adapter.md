# Phase 2 Lightcurve Adapter Slice

## Scope

- Extended `utils.stingray_compat.make_lightcurve` to preserve `mjdref`.
- Removed the final direct `Lightcurve` import from `dave_engine.py`.
- Moved background lightcurve reconstruction after BACKSCAL correction through
  the adapter boundary.
- Added focused adapter coverage for `mjdref` preservation.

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
exercise the lightcurve generation path after moving the final direct
`Lightcurve` construction behind the adapter boundary.

## Known Gaps

- `dave_engine.py` still imports Stingray simulator and modeling APIs directly.
  Continue migrating these one workflow at a time with fixture-backed
  regression tests.
