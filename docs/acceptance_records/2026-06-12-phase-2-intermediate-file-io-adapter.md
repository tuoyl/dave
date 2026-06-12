# Phase 2 Acceptance Record: Intermediate File I/O Adapter

Date: 2026-06-12

## Scope

- Moved HENDRICS intermediate-file save/load calls behind `utils.stingray_compat`.
- Added adapter helpers for:
  - `save_intermediate_object`
  - `load_intermediate_object`
- Updated `dave_reader.py` so intermediate-file helpers call the adapter instead of importing `hendrics.io.save_lcurve`, `save_events`, `save_pds`, or `get_file_type` locally.
- Kept the existing save/load behavior and fallback to `load_data` through the adapter boundary.

## Files Changed

- `src/main/python/utils/stingray_compat.py`
- `src/main/python/utils/dave_reader.py`
- `src/test/python/test/utils/test_stingray_compat.py`
- `src/test/python/test/utils/test_dave_reader.py`

## Acceptance Checks

```bash
python -m py_compile src/main/python/utils/stingray_compat.py src/main/python/utils/dave_reader.py src/test/python/test/utils/test_stingray_compat.py src/test/python/test/utils/test_dave_reader.py
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_stingray_compat.py src/test/python/test/utils/test_dave_reader.py -q
```

## Result

- `test_stingray_compat.py` plus `test_dave_reader.py`: 30 passed, 4 warnings.

## Notes

- Remaining warnings are existing environment/fixture warnings from optional `numba`, NetCDF availability, Stingray time sorting, and HENDRICS FITS light-curve handling.
- This continues Phase 2 adapter work by keeping HENDRICS intermediate-file API usage out of `dave_reader.py`.
