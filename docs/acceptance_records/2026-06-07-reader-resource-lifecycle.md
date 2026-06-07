# Reader Resource Lifecycle Slice

## Context

- Date: 2026-06-07
- Branch: `revive/refactor-foundation`
- Scope: FITS file handle lifecycle in reader code and tests.

## Changes Made

- Wrapped `get_file_dataset()` FITS dispatch in `try/finally` so the opened
  `HDUList` is closed for events, light curve, RMF, GTI, unsupported, and
  exception paths.
- Wrapped `get_stingray_object()` FITS dispatch in `try/finally` for the same
  lifecycle guarantee.
- Changed the light curve branch in `get_stingray_object()` from the undefined
  `load_lcurve` symbol to the already imported HENDRICS `load_data` helper.
- Updated `test_dave_reader.py` direct FITS opens to use context managers.

## Scientific Impact

Affected workflows:

- FITS event, light curve, RMF, and GTI loading paths release file handles more
  consistently.

Behavior changed:

- No expected numeric or data-model behavior change.
- `get_stingray_object()` light curve loading can now reach the existing
  `load_data` path instead of failing on an undefined symbol.

## Tests And Checks

Commands run:

```bash
python -m py_compile src/main/python/utils/dave_reader.py
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_reader.py -q
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py::test_get_divided_lightcurve_ds -q
conda run -n dave-dev python -m pytest src/test/python -q
```

Results:

- Dave reader tests: `9 passed, 4 warnings`
- Targeted engine test: `1 passed, 3 warnings`
- Full Python suite: `52 passed, 8 warnings`

## Residual Risk

- Remaining warnings are from optional dependency availability, Stingray sorting
  fixture event times, HENDRICS FITS light curve warning, and a deprecated
  Stingray cross spectrum argument path.
- Some helper functions still rely on callers to decide whether a passed
  `HDUList` is owned by the helper or by the caller.
