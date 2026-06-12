# Phase 2 Acceptance: Lightcurve FITS Reader Adapter

Date: 2026-06-12

## Scope

- Moved the HENDRICS FITS lightcurve conversion path behind `utils.stingray_compat`.
- Removed direct `hendrics.lcurve.lcurve_from_fits` and `hendrics.io.load_data` imports from `dave_reader.py`.
- Kept the existing reader behavior: HENDRICS `load_data()` returns the serialized lightcurve mapping consumed by DAVE's current dataset conversion path.
- Added adapter coverage for FITS lightcurve loading and a static guard against reintroducing direct HENDRICS lightcurve reader imports in `dave_reader.py`.

## Files

- `src/main/python/utils/stingray_compat.py`
- `src/main/python/utils/dave_reader.py`
- `src/test/python/test/utils/test_stingray_compat.py`
- `src/test/python/test/utils/test_dave_reader.py`

## Verification

```bash
python -m py_compile src/main/python/utils/stingray_compat.py src/main/python/utils/dave_reader.py src/test/python/test/utils/test_stingray_compat.py src/test/python/test/utils/test_dave_reader.py
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_stingray_compat.py src/test/python/test/utils/test_dave_reader.py -q
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py -q
```

## Results

- `py_compile`: passed.
- `test_stingray_compat.py` plus `test_dave_reader.py`: 32 passed, 5 warnings.
- `test_dave_engine.py`: 5 passed, 5 warnings.

## Notes

- Warnings are existing environment/library warnings from missing optional `numba`, HENDRICS pickle fallback, FITS lightcurve absolute-time warning, and Stingray time sorting.
- This continues Phase 2 by reducing direct HENDRICS API knowledge outside `stingray_compat.py`.
