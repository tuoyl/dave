# Phase 3 Service Transport Method Contract

Date: 2026-06-12

## Scope

- Added frontend/server contract coverage for `Service` transport declarations.
- Verified each declared frontend transport maps to a compatible Flask route
  HTTP method:
  - `ajax-json` and `ajax-form` require `POST`;
  - `jquery-get` and `sse` require `GET`;
  - `internal-json-helper` must not declare a route endpoint.
- Documented the L3 acceptance rule for transport/method alignment.

## Commands

```bash
python -m py_compile src/test/python/test/api/test_frontend_contract.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_frontend_contract.py -q
conda run -n dave-dev python tools/run_api_contract_checks.py
```

## Results

- Targeted frontend contract tests passed.
- Aggregate API contract harness passed.

## Scientific Coverage

- No scientific algorithm behavior changed.
- This protects GUI/server request routing for every declared `Service` method
  before endpoint or frontend modernization work.

## Known Gaps

- This is a static contract check. It does not replace interactive GUI smoke
  tests or endpoint workflow regression tests.
