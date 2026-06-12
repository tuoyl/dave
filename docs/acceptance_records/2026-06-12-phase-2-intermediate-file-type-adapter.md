# Phase 2 Acceptance Record: Intermediate File Type Adapter

Date: 2026-06-12

## Scope

- Moved Stingray object type checks used by intermediate-file read/write paths behind `utils.stingray_compat`.
- Added adapter helpers for:
  - `is_event_list`
  - `is_lightcurve`
  - `is_cross_spectrum`
- Updated `dave_reader.py` so it no longer imports Stingray `Lightcurve`, `EventList`, or `Crossspectrum` classes inside intermediate-file helpers.
- Kept save/load behavior unchanged.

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

- `test_stingray_compat.py` plus `test_dave_reader.py`: 28 passed, 4 warnings.

## Notes

- Remaining warnings are existing environment/fixture warnings from optional `numba`, NetCDF availability, Stingray time sorting, and HENDRICS FITS light-curve handling.
- This continues Phase 2 adapter work by reducing direct Stingray API layout knowledge outside `stingray_compat.py`.
