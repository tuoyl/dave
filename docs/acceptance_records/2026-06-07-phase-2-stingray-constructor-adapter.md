# Phase 2 Stingray Constructor Adapter Slice

## Scope

- Moved EventList construction, Lightcurve construction, GTI joining, and GTI
  exposure-length calculation behind `utils.stingray_compat`.
- Updated `dataset_helper.py` to call the adapter instead of importing those
  Stingray APIs directly.
- Added focused adapter tests for EventList, Lightcurve, GTI join, and GTI
  length behavior.
- Prefer modern Stingray `get_total_gti_length` while keeping a legacy fallback
  to `gti_len`.

## Commands

```bash
python -m py_compile src/main/python/utils/stingray_compat.py src/main/python/utils/dataset_helper.py src/test/python/test/utils/test_stingray_compat.py
conda run -n dave-dev python -m pytest src/test/python/test/utils/test_stingray_compat.py -q
conda run -n dave-dev python -m pytest src/test/python/test/model src/test/python/test/utils/test_dave_reader.py src/test/python/test/utils/test_dataset_helper.py -q
conda run -n dave-dev python -m pytest src/test/python/test/api -q
git diff --check
```

Result:

- Adapter tests passed: 3 passed, 2 warnings.
- Model/reader/dataset helper tests passed: 32 passed, 5 warnings.
- Full API test suite passed: 88 passed, 12 warnings.

## Scientific Coverage

No scientific algorithm changed. Existing reader, dataset helper, model, and API
fixture tests verify that EventList, Lightcurve, and GTI behavior remains
compatible after moving these Stingray calls behind the adapter.

## Known Gaps

- `dave_engine.py` still imports many Stingray classes and functions directly.
  Those should move behind the adapter workflow by workflow, with regression
  tests for each scientific operation.
