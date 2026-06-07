# Phase 2 Dynamical Spectrum Adapter Slice

## Scope

- Moved `DynamicalPowerspectrum` construction behind `utils.stingray_compat`.
- Removed the direct `DynamicalPowerspectrum` import from `dave_engine.py`.
- Kept `dave_engine.py` responsible for light curve preparation, GTI splitting,
  frequency filtering, and response payload shaping.
- Added focused adapter coverage for dynamical power spectrum frequency,
  time, and dynamic-power grids.

## Commands

```bash
python -m py_compile src/main/python/utils/stingray_compat.py src/main/python/utils/dave_engine.py src/test/python/test/utils/test_stingray_compat.py
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_stingray_compat.py -q
conda run -n dave-dev python -m pytest src/test/python/test/api/test_server.py::test_get_dynamical_spectrum_for_local_events_file src/test/python/test/api/test_server.py::test_get_dynamical_spectrum_reports_invalid_source_file -q
conda run -n dave-dev python -m pytest src/test/python/test/api -q
git diff --check
```

Result:

- Adapter tests passed: 11 passed, 2 warnings.
- Dynamical-spectrum API regression tests passed: 2 passed, 3 warnings.
- Full API test suite passed: 88 passed, 12 warnings.

## Scientific Coverage

No scientific algorithm changed. The existing dynamical-spectrum API fixture
test continues to verify frequency bins, dynamic power rows, time bins,
duration, and GTI-splitting warning behavior after the Stingray constructor was
moved behind the adapter boundary.

## Known Gaps

- `dave_engine.py` still imports standard power-spectrum, covariance,
  lag-energy, RMS, simulator, and modeling APIs directly. Continue migrating
  those one workflow at a time with fixture-backed regression tests.
