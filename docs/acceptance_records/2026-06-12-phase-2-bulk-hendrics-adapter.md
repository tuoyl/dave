# Phase 2 Acceptance: Bulk HENDRICS Adapter

Date: 2026-06-12

## Scope

- Moved bulk-analysis HENDRICS CLI entrypoints behind `utils.stingray_compat`.
- Moved the HENDRICS intermediate-file extension constant behind `utils.stingray_compat`.
- Updated `dave_bulk.py` to call adapter helpers instead of importing `hendrics.lcurve`, `hendrics.fspec`, or `HEN_FILE_EXTENSION` directly.
- Added static and behavioral tests for bulk lightcurve argument forwarding.

## Files

- `src/main/python/utils/stingray_compat.py`
- `src/main/python/utils/dave_bulk.py`
- `src/test/python/test/utils/test_stingray_compat.py`
- `src/test/python/test/utils/test_dave_bulk.py`

## Verification

```bash
python -m py_compile src/main/python/utils/stingray_compat.py src/main/python/utils/dave_bulk.py src/test/python/test/utils/test_stingray_compat.py src/test/python/test/utils/test_dave_bulk.py
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_stingray_compat.py src/test/python/test/utils/test_dave_bulk.py -q
conda run -n dave-dev python -m pytest src/test/python/test/api/test_server.py::test_bulk_analisys_for_intermediate_lightcurve_file -q
```

## Results

- `py_compile`: passed.
- `test_stingray_compat.py` plus `test_dave_bulk.py`: 25 passed, 3 warnings.
- Bulk route test: 1 passed, 2 warnings.

## Notes

- Warnings are existing environment/library warnings from missing optional `numba`, HENDRICS pickle fallback, and HENDRICS FITS lightcurve absolute-time warning.
- This leaves `utils.stingray_compat` as the only production module directly importing HENDRICS CLI entrypoints for bulk analysis.
