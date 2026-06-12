# Phase 2 Acceptance Record: Model Helper Fit Adapter

Date: 2026-06-12

## Scope

- Moved `model_helper.py` PSD fitting calls behind `utils.stingray_compat`.
- Added `fit_psd_log_likelihood` to wrap the selected Stingray `PSDLogLikelihood` and `ParameterEstimation` APIs.
- Updated Gaussian and Lorentz-plus-constant fit helpers to use the adapter.
- Added a static guard so future edits do not reintroduce direct `stingray.modeling` imports in `model_helper.py`.

## Files Changed

- `src/main/python/utils/stingray_compat.py`
- `src/main/python/utils/model_helper.py`
- `src/test/python/test/utils/test_stingray_compat.py`
- `src/test/python/test/utils/test_model_helper.py`

## Acceptance Checks

```bash
python -m py_compile src/main/python/utils/stingray_compat.py src/main/python/utils/model_helper.py src/test/python/test/utils/test_stingray_compat.py src/test/python/test/utils/test_model_helper.py
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_stingray_compat.py src/test/python/test/utils/test_model_helper.py -q
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_dave_engine.py -q
```

## Result

- `test_stingray_compat.py` plus `test_model_helper.py`: 23 passed, 2 warnings.
- `test_dave_engine.py`: 5 passed, 5 warnings.

## Notes

- Remaining warnings are existing environment/fixture warnings from optional `numba`, NetCDF availability, Stingray time sorting, and HENDRICS FITS light-curve handling.
- This continues Phase 2 adapter work by removing direct Stingray modeling API knowledge from `model_helper.py`.
