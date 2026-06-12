# Phase 3 Acceptance Record: Subscribe Initial Event Contract

Date: 2026-06-12
Branch: `revive/refactor-foundation`

## Scope

- Tightened the `subscribe` SSE success response contract.
- The response must now start with the complete initial SSE comment event `: connected\n\n`, not merely any text prefixed with `: connected`.
- Added contract assertion coverage for incomplete or malformed initial comment prefixes.
- Verified the real `/subscribe` route still emits the expected first event.

## Files Changed

- `src/test/python/test/api/contract_assertions.py`
- `src/test/python/test/api/test_contract_assertions.py`

## Verification

```bash
python -m py_compile src/test/python/test/api/contract_assertions.py src/test/python/test/api/test_contract_assertions.py
```

Result: passed.

```bash
conda run -n dave-dev python -m pytest src/test/python/test/api/test_contract_assertions.py src/test/python/test/api/test_server.py::test_subscribe_route_opens_event_stream_and_sends_initial_comment -q
```

Result: `93 passed, 2 warnings in 8.80s`.

```bash
conda run -n dave-dev python tools/run_api_contract_checks.py
```

Result: passed.

- API contract runner tests: `6 passed in 0.05s`
- Contract assertions: `92 passed in 0.27s`
- Endpoint contracts: `655 passed, 2 warnings in 10.26s`
- Frontend contracts: `49 passed, 2 warnings in 8.25s`
- API route contracts: `47 passed, 12 warnings in 18.93s`

## Notes

- This preserves the existing streaming route behavior while making the SSE contract precise enough to catch prefix-only drift.
- Warnings are the existing Stingray/HENDRICS environment and fixture warnings; no new warnings were introduced by this slice.
