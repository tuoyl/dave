# Phase 2 Lag-Energy Spectrum Adapter Slice

## Scope

- Moved `LagEnergySpectrum` construction behind `utils.stingray_compat`.
- Extended `make_event_list` to preserve Stingray `energy` values when a
  workflow needs an energy-aware event list.
- Removed the direct `LagEnergySpectrum` import from `dave_engine.py`.
- Kept `dave_engine.py` responsible for PDS creation, frequency-range
  selection, energy-range selection, and result payload shaping.
- Added focused adapter coverage for energy-aware event lists and lag-energy
  spectrum energy bins.

## Commands

```bash
python -m py_compile src/main/python/utils/stingray_compat.py src/main/python/utils/dave_engine.py src/test/python/test/utils/test_stingray_compat.py
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_stingray_compat.py -q
conda run -n dave-dev python -m pytest src/test/python/test/api/test_server.py::test_get_phase_lag_spectrum_for_rmf_enriched_events_file -q
conda run -n dave-dev python -m pytest src/test/python/test/api -q
git diff --check
```

Result:

- Adapter tests passed: 13 passed, 2 warnings.
- Phase-lag API regression test passed: 1 passed, 3 warnings.
- Full API test suite passed: 88 passed, 12 warnings.

## Scientific Coverage

No scientific algorithm changed. The existing RMF-enriched phase-lag API
fixture test continues to verify energy bin centers, lag values, lag errors,
frequency range, and duration after moving Stingray event-list and lag-energy
construction behind the adapter boundary.

## Known Gaps

- `dave_engine.py` still imports power-spectrum, RMS, simulator, and modeling
  APIs directly. Continue migrating these one workflow at a time with
  fixture-backed regression tests.
