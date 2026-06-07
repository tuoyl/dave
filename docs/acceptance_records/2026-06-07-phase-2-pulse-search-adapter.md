# Phase 2 Pulse Search Adapter Slice

## Scope

- Moved Stingray pulse-search helpers behind `utils.stingray_compat`.
- Removed direct `z_n_search`, `epoch_folding_search`, `phaseogram`, and
  `search_best_peaks` imports from `dave_engine.py`.
- Kept `dave_engine.py` responsible for request validation, dataset filtering,
  and result shaping while the adapter owns external pulse-search calls.
- Added focused adapter coverage for Z^2_n search, epoch folding search,
  candidate peak selection, and phaseogram output structure.

## Commands

```bash
python -m py_compile src/main/python/utils/stingray_compat.py src/main/python/utils/dave_engine.py src/test/python/test/utils/test_stingray_compat.py
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_stingray_compat.py -q
conda run -n dave-dev python -m pytest src/test/python/test/api/test_server.py::test_get_pulse_search_for_local_events_file src/test/python/test/api/test_server.py::test_get_phaseogram_for_local_events_file -q
conda run -n dave-dev python -m pytest src/test/python/test/api -q
git diff --check
```

Result:

- Adapter tests passed: 9 passed, 2 warnings.
- Pulse-search and phaseogram API regression tests passed: 2 passed, 3 warnings.
- Full API test suite passed: 88 passed, 12 warnings.

## Scientific Coverage

No scientific algorithm changed. The pulse-search and phaseogram API fixture
tests continue to exercise the same Stingray operations through the adapter
boundary, while adapter tests verify that returned grids and bin arrays remain
aligned for downstream DAVE result formatting.

## Known Gaps

- `dave_engine.py` still imports multiple spectral, covariance, and modeling
  Stingray APIs directly. Continue migrating those by workflow with focused
  scientific regression coverage.
