# Phase 3 Shared Error Response Contracts

## Scope

- Added a shared `assert_error_response_contract` helper for request
  validation, endpoint, and engine error payloads.
- Validated common error shape fields:
  - HTTP status;
  - `code`;
  - `location`;
  - non-empty string `error`;
  - list-valued `fields`;
  - optional `expected_type` only for typed validation failures.
- Routed existing endpoint and engine error assertions in `test_server.py`
  through the shared helper while preserving exact message checks.
- Added direct helper tests for structured validation errors, wrong statuses,
  and unexpected payload keys.
- Did not change server error payload construction.

## Commands

```bash
python -m py_compile src/test/python/test/api/contract_assertions.py src/test/python/test/api/test_contract_assertions.py src/test/python/test/api/test_server.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_contract_assertions.py -q
conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py src/test/python/test/api/test_server.py -q
conda run -n dave-dev python -m pytest src/test/python/test/api/test_server.py::test_get_fit_powerspectrum_result_for_local_events_file -q
conda run -n dave-dev python -m pytest src/test/python/test/api/test_server.py -q
conda run -n dave-dev python -m pytest src/test/python/test/api -q
git diff --check
```

Result:

- Contract assertion helper tests passed: 17 passed.
- Endpoint plus server tests passed: 540 passed, 12 warnings.
- Targeted fit-result server test passed: 1 passed, 3 warnings.
- Server API tests passed: 47 passed, 12 warnings.
- Full API test suite passed on rerun: 567 passed, 12 warnings.

## Transient Failure Note

The first full API run in this slice failed once in
`test_get_fit_powerspectrum_result_for_local_events_file` because the fitted
parameter `err` value returned `0.2589472545850472`, just outside the existing
`pytest.approx(0.2594, rel=1e-3)` assertion. The same test passed when rerun
directly, `test_server.py` passed as a file, and the full API suite then passed
on rerun. This slice does not change the fit implementation or tolerance.

## Contract Coverage

Error responses now fail shared contract assertions when:

- status does not match the declared contract;
- `code` does not match the expected error code;
- `location` does not match the declared contract;
- `error` is missing, non-string, or empty;
- `fields` is missing or not a list;
- unexpected diagnostic keys such as traceback data appear in the payload;
- `expected_type` appears on an error code that does not support typed
  validation details.

## Known Gaps

- Server request-validation route tests now use the shared error helper, and
  `test_server_request_validation_tests_use_shared_error_helper` prevents the
  covered route tests from drifting back to inline payload assertions.
- The transient fit-result numeric instability needs a dedicated scientific
  regression/tolerance audit before changing expected values.
