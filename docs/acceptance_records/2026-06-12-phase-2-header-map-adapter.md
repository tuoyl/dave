# Phase 2 Acceptance: Header Map Adapter

Date: 2026-06-12

## Scope

- Moved Stingray/Astropy header normalization behind `utils.stingray_compat`.
- Updated `model/dataset.py` so it only retrieves an object's raw `header` value and logs the existing missing-header warning.
- Preserved DAVE's existing header and header-comment maps for Astropy Header strings and dictionary headers.
- Added static coverage so `model/dataset.py` does not reintroduce direct Astropy FITS Header parsing.

## Files

- `src/main/python/utils/stingray_compat.py`
- `src/main/python/model/dataset.py`
- `src/test/python/test/utils/test_stingray_compat.py`
- `src/test/python/test/model/test_dataset.py`

## Verification

```bash
python -m py_compile src/main/python/utils/stingray_compat.py src/main/python/model/dataset.py src/test/python/test/utils/test_stingray_compat.py src/test/python/test/model/test_dataset.py
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_stingray_compat.py src/test/python/test/model/test_dataset.py -q
conda run -n dave-dev python -m pytest src/test/python/test/model src/test/python/test/utils -q
```

## Results

- `py_compile`: passed.
- Focused adapter/model tests: 33 passed, 3 warnings.
- L2 model plus utils tests: 71 passed, 7 warnings.

## Notes

- Warnings are existing environment/library warnings from missing optional `numba`, HENDRICS pickle fallback, Stingray time sorting, and HENDRICS FITS lightcurve absolute-time handling.
- This keeps data-model conversion behavior stable while reducing direct external scientific-library parsing details outside the adapter boundary.
