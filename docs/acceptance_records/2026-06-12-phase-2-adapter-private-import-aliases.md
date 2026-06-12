# Phase 2 Acceptance Record: Adapter Private Import Aliases

Date: 2026-06-12

## Scope

Phase 2 keeps Stingray and HENDRICS API drift behind `utils/stingray_compat.py`. This record adds a static acceptance guard that imported Stingray/HENDRICS symbols inside the adapter stay private to the adapter module namespace.

## Change

- Added `test_stingray_compat_imports_external_symbols_as_private_aliases` in `src/test/python/test/utils/test_stingray_compat.py`.
- The test parses `src/main/python/utils/stingray_compat.py` with Python's AST and fails if any direct `stingray` or `hendrics` import:
  - uses a wildcard import;
  - omits an alias;
  - aliases to a public name instead of a leading-underscore private name.

## Acceptance Criteria

- Production modules outside `utils/stingray_compat.py` still cannot import `stingray` or `hendrics` directly.
- External Stingray/HENDRICS symbols imported by the adapter stay private implementation details.
- The focused Stingray compatibility tests pass.
- The wider utils test shard passes.

## Validation

```bash
conda run -n dave-dev python -m py_compile src/test/python/test/utils/test_stingray_compat.py
# passed
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_stingray_compat.py -q
# 26 passed, 3 warnings
conda run -n dave-dev python -m pytest src/test/python/test/utils -q
# 50 passed, 7 warnings
git diff --check
# passed
```

Warnings were the existing optional `numba`, HENDRICS NetCDF fallback, Stingray time sorting, and HENDRICS FITS lightcurve warnings.
