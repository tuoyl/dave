# Phase 3 Frontend Payload Record Sync

## Context

- Date: 2026-06-12
- Branch: `revive/refactor-foundation`
- Scope: Keep Phase 3 frontend payload acceptance notes aligned with the
  current frontend contract harness.

## Changes Made

- Added a frontend contract meta-test that requires the fit, pulsar/phaseogram,
  AGN, and Service wrapper payload acceptance records to remain present.
- Updated earlier fit, pulsar/phaseogram, and server-error-helper acceptance
  records so resolved frontend payload gaps now point at the later records that
  closed them.

## Compatibility Impact

Affected workflows:

- Phase 3 API/frontend contract harness.
- Acceptance-record maintenance for frontend payload work.

Behavior changed:

- Runtime behavior is unchanged.
- `test_frontend_contract.py` now fails if the key frontend payload acceptance
  records disappear from `docs/acceptance_records/`.

## Tests And Checks

Commands run:

```bash
conda run -n dave-dev python -m pytest src/test/python/test/api/test_frontend_contract.py::test_frontend_payload_acceptance_records_are_present -q
conda run -n dave-dev python tools/run_api_contract_checks.py
```

Results:

- Focused acceptance-record meta-test: 1 passed, 2 warnings.
- Full API contract runner passed, including:
  - 12 API runner tests;
  - 105 contract assertion tests;
  - 761 endpoint contract tests;
  - 59 frontend contract tests;
  - 49 API route contract tests.

## Known Gaps

- This is a harness and acceptance-record sync. It does not execute browser
  JavaScript or add new boundary-value validation cases.
