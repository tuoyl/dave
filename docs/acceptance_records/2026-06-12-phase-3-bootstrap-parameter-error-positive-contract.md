# Phase 3 Acceptance Record: Bootstrap Parameter Error Positive Contract

Date: 2026-06-12

## Scope

Bootstrap response contracts already rejected malformed parameter-error
dictionaries. This slice adds an explicit positive contract test so the shared
success-response helper proves that valid Bootstrap parameter-error objects are
accepted.

## Change

- Added `test_series_list_contract_allows_parameter_error_objects` in
  `src/test/python/test/api/test_contract_assertions.py`.
- The positive fixture verifies the `get_bootstrap_results` contract accepts a
  `parameter_errors` series containing objects with:
  - integer `index`;
  - non-blank string `name`;
  - non-empty numeric finite `err` list.
- Updated the earlier fit-result acceptance record to point to this closure
  instead of continuing to list Bootstrap parameter-error dictionaries as an
  open schema gap.

## Acceptance Criteria

- Bootstrap parameter-error dictionaries have a positive schema contract.
- Existing negative parameter-error contract tests still pass.
- The aggregate Phase 3 API contract harness passes.

## Validation

```bash
conda run -n dave-dev python -m pytest src/test/python/test/api/test_contract_assertions.py -q
# 94 passed

conda run -n dave-dev python tools/run_api_contract_checks.py
# api-contract-runner-tests: 12 passed
# contract-assertions: 94 passed
# endpoint-contracts: 732 passed, 2 warnings
# frontend-contracts: 55 passed, 2 warnings
# api-route-contracts: 47 passed, 12 warnings
```

## Known Gaps

- Bootstrap scientific output is still not a deterministic golden numeric
  regression across repeated fixed-seed calls. This record closes the API schema
  contract only; reproducible Bootstrap science values remain a Phase 2
  algorithm task.
