# Phase 3 Acceptance Record: Energy Channel Map Contract

Date: 2026-06-12
Branch: `revive/refactor-foundation`

## Scope

- Tightened the `energy-channel-map` success response contract for `apply_rmf_file_to_dataset`.
- Required RMF-derived energy maps to be non-empty lists of finite numeric values.
- Rejected boolean and non-numeric values explicitly instead of letting them pass through generic numeric checks.
- Required channel energy values to be non-decreasing, matching the expected channel-ordered RMF/EBOUNDS response shape used by the GUI.
- Added negative assertion tests for empty maps, non-numeric values, boolean values, and decreasing energy values.

## Files Changed

- `src/test/python/test/api/contract_assertions.py`
- `src/test/python/test/api/test_contract_assertions.py`

## Verification

```bash
python -m py_compile src/test/python/test/api/contract_assertions.py src/test/python/test/api/test_contract_assertions.py
```

Result: passed.

```bash
conda run -n dave-dev python -m pytest src/test/python/test/api/test_contract_assertions.py -q
```

Result: `77 passed in 0.21s`.

```bash
conda run -n dave-dev python tools/run_api_contract_checks.py
```

Result: passed.

- API contract runner tests: `6 passed in 0.05s`
- Contract assertions: `77 passed in 0.24s`
- Endpoint contracts: `653 passed, 2 warnings in 9.87s`
- Frontend contracts: `40 passed, 2 warnings in 6.92s`
- API route contracts: `47 passed, 12 warnings in 21.95s`

## Notes

- Existing `apply_rmf_file_to_dataset` route fixtures satisfy the non-empty, finite, and non-decreasing energy-map invariants.
- Warnings are the existing Stingray/HENDRICS environment and fixture warnings; no new warnings were introduced by this slice.
