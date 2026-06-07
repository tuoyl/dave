# Phase 2 Cross Spectrum Adapter Slice

## Scope

- Moved cross-spectrum GTI intersection behind `utils.stingray_compat`.
- Moved single and averaged cross-spectrum construction behind
  `utils.stingray_compat`.
- Removed direct `Crossspectrum`, `AveragedCrossspectrum`, and
  `cross_two_gtis` imports from `dave_engine.py`.
- Kept `dave_engine.py` responsible for request validation, light curve
  preparation, and result payload shaping.
- Added focused adapter coverage for GTI intersection, single cross spectrum,
  and averaged cross spectrum construction.

## Commands

```bash
python -m py_compile src/main/python/utils/stingray_compat.py src/main/python/utils/dave_engine.py src/test/python/test/utils/test_stingray_compat.py
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_stingray_compat.py -q
conda run -n dave-dev python -m pytest src/test/python/test/api/test_server.py::test_get_cross_spectrum_for_local_events_file src/test/python/test/api/test_server.py::test_get_cross_spectrum_reports_invalid_source_file_1 src/test/python/test/api/test_server.py::test_get_cross_spectrum_reports_invalid_source_file_2 -q
conda run -n dave-dev python -m pytest src/test/python/test/api -q
git diff --check
```

Result:

- Adapter tests passed: 10 passed, 2 warnings.
- Cross-spectrum API regression tests passed: 3 passed, 3 warnings.
- Full API test suite passed: 88 passed, 12 warnings.

## Scientific Coverage

No scientific algorithm changed. The cross-spectrum API fixture test continues
to exercise the same Stingray computation path through the adapter boundary,
while adapter tests verify that GTI intersection and cross-spectrum
construction still return objects with the frequency and power arrays expected
by DAVE's result formatter.

## Known Gaps

- `dave_engine.py` still imports power-spectrum, dynamical-spectrum,
  covariance, lag-energy, RMS, simulator, and modeling APIs directly. Continue
  migrating these one workflow at a time with fixture-backed regression tests.
