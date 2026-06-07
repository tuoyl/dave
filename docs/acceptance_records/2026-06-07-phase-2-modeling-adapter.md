# Phase 2 Modeling Adapter Slice

## Scope

- Moved `PSDPosterior`, `PSDLogLikelihood`, and `PSDParEst` construction behind
  `utils.stingray_compat`.
- Removed the final direct Stingray import from `dave_engine.py`.
- Kept `dave_engine.py` responsible for DAVE model conversion, prior
  conversion, fit method selection, MCMC sampling orchestration, and result
  payload shaping.
- Added focused adapter coverage for likelihood creation, posterior creation,
  parameter-estimator creation, and a minimal constant-model fit.

## Commands

```bash
python -m py_compile src/main/python/utils/stingray_compat.py src/main/python/utils/dave_engine.py src/test/python/test/utils/test_stingray_compat.py
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_stingray_compat.py -q
conda run -n dave-dev python -m pytest src/test/python/test/api/test_server.py::test_get_fit_powerspectrum_result_for_local_events_file src/test/python/test/api/test_server.py::test_get_bootstrap_results_for_local_events_file src/test/python/test/api/test_server.py::test_get_fit_lomb_scargle_result_for_local_events_file -q
conda run -n dave-dev python -m pytest src/test/python/test/api -q
git diff --check
rg -n "from stingray|import stingray|from astropy|import astropy|from hendrics|import hendrics" src/main/python/utils/dave_engine.py
```

Result:

- Adapter tests passed: 17 passed, 2 warnings.
- Fit PDS, bootstrap, and fit Lomb-Scargle API regression tests passed:
  3 passed, 3 warnings.
- Full API test suite passed: 88 passed, 12 warnings.
- Direct scientific-library import search returned no matches in
  `dave_engine.py`.

## Scientific Coverage

No scientific algorithm changed. Existing fitting API fixtures continue to
verify fit parameters and fit statistics after moving Stingray modeling object
construction behind the adapter boundary.

## Known Gaps

- `dave_engine.py` is still a large orchestration module. Phase 2's adapter
  boundary is now in place for its direct Stingray/Astropy/HENDRICS imports,
  but later phases should split request-independent scientific operations into
  smaller tested services.
