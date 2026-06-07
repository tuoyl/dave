# Phase 2 Power Spectrum Adapter Slice

## Scope

- Moved single, averaged, and empty power-spectrum construction behind
  `utils.stingray_compat`.
- Updated the adapter to use modern Stingray `data=` constructor arguments for
  power-spectrum objects.
- Removed direct `Powerspectrum`, `AveragedPowerspectrum`, and `EventList`
  construction from `dave_engine.py`.
- Reused `make_event_list` in RMS and white-noise helper paths.
- Kept `dave_engine.py` responsible for light curve preparation, GTI handling,
  rebinning, fitting orchestration, RMS computation, and result payload
  shaping.
- Added focused adapter coverage for single, averaged, and empty power-spectrum
  objects.

## Commands

```bash
python -m py_compile src/main/python/utils/stingray_compat.py src/main/python/utils/dave_engine.py src/test/python/test/utils/test_stingray_compat.py
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_stingray_compat.py -q
conda run -n dave-dev python -m pytest src/test/python/test/api/test_server.py::test_get_power_density_spectrum_for_local_events_file src/test/python/test/api/test_server.py::test_get_fit_powerspectrum_result_for_local_events_file src/test/python/test/api/test_server.py::test_get_bootstrap_results_for_local_events_file src/test/python/test/api/test_server.py::test_get_rms_spectrum_for_rmf_enriched_events_file src/test/python/test/api/test_server.py::test_get_rms_vs_countrate_for_rmf_enriched_events_file src/test/python/test/api/test_server.py::test_get_fit_lomb_scargle_result_for_local_events_file -q
conda run -n dave-dev python -m pytest src/test/python/test/api -q
git diff --check
```

Result:

- Adapter tests passed: 14 passed, 2 warnings.
- Power-spectrum, bootstrap, RMS, and Lomb-Scargle fitting API regression tests
  passed: 6 passed, 6 warnings.
- Full API test suite passed: 88 passed, 12 warnings.

## Scientific Coverage

No scientific algorithm changed. Existing API fixtures continue to cover
standard PDS output, model fitting, bootstrap simulation output, RMS spectrum,
RMS-vs-countrate, and Lomb-Scargle fitting after moving power-spectrum
construction behind the adapter boundary.

## Known Gaps

- `dave_engine.py` still imports `Lightcurve`, `excess_variance`,
  Stingray simulator, and Stingray modeling APIs directly. Continue migrating
  these one workflow at a time with fixture-backed regression tests.
