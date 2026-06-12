# Phase 2 Production Adapter Boundary Guard

Date: 2026-06-12

## Scope

- Added a static adapter-boundary guard to `test_stingray_compat.py`.
- Required production code under `src/main/python` to keep direct `stingray`
  and `hendrics` imports inside `utils/stingray_compat.py`.
- Preserved existing focused adapter behavior tests while adding a broader
  regression check against future direct scientific-library imports.

## Commands

```bash
conda run -n dave-dev python -m py_compile src/test/python/test/utils/test_stingray_compat.py
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_stingray_compat.py -q
conda run -n dave-dev python -m pytest src/test/python/test/utils -q
git diff --check
```

## Results

- `test_stingray_compat.py` passed: 25 tests.
- Utility tests passed: 49 tests.
- Whitespace validation passed.

## Scientific Coverage

- No scientific behavior changed.
- This strengthens Phase 2 by making `utils/stingray_compat.py` the enforced
  production boundary for Stingray and HENDRICS imports.

## Known Gaps

- Warnings are existing environment/library warnings from optional `numba`,
  HENDRICS NetCDF fallback, Stingray time sorting, and HENDRICS FITS lightcurve
  handling.
