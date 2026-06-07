# Phase 2 Covariance Spectrum Adapter Slice

## Scope

- Moved `Covariancespectrum` construction behind `utils.stingray_compat`.
- Removed the direct `Covariancespectrum` import from `dave_engine.py`.
- Kept `dave_engine.py` responsible for event filtering, energy band
  construction, RMF-enriched energy values, and result payload shaping.
- Added focused adapter coverage for covariance and covariance-error arrays.

## Commands

```bash
python -m py_compile src/main/python/utils/stingray_compat.py src/main/python/utils/dave_engine.py src/test/python/test/utils/test_stingray_compat.py
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_stingray_compat.py -q
conda run -n dave-dev python -m pytest src/test/python/test/api/test_server.py::test_get_covariance_spectrum_for_rmf_enriched_events_file -q
conda run -n dave-dev python -m pytest src/test/python/test/api -q
git diff --check
```

Result:

- Adapter tests passed: 12 passed, 2 warnings.
- Covariance-spectrum API regression test passed: 1 passed, 3 warnings.
- Full API test suite passed: 88 passed, 12 warnings.

## Scientific Coverage

No scientific algorithm changed. The existing RMF-enriched covariance-spectrum
API fixture test continues to verify energy band centers, covariance values,
and covariance errors after moving Stingray construction behind the adapter
boundary.

## Known Gaps

- `dave_engine.py` still imports power-spectrum, lag-energy, RMS, simulator,
  and modeling APIs directly. Continue migrating these one workflow at a time
  with fixture-backed regression tests.
