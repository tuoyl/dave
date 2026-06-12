# Phase 3 Frontend Service Runtime Harness

## Scope

- Added a Node VM runtime harness for `src/main/resources/static/scripts/service.js`.
- Executes the legacy `Service` constructor with controlled jQuery,
  `EventSource`, `isNull`, and `log` globals.
- Verifies current callback behavior for:
  - `make_ajax_call` POST URL, JSON body, success callback, and explicit error
    callback;
  - fallback from missing `errorFn` to the success callback;
  - synchronous `$.ajax` exception forwarding as `{ "error": e }` with `null`
    return;
  - upload form success, error, payload, and upload progress callback wiring;
  - `get_dataset_schema` success `params` forwarding and failure callback;
  - `get_dataset_header` success and failure callback reuse;
  - `append_file_to_dataset` success `params` forwarding and failure callback;
  - `apply_rmf_file_to_dataset` payload construction plus success and failure
    callback reuse;
  - server-sent event message forwarding through `subscribe_to_server_messages`.
- Did not change frontend runtime behavior.

## Commands

```bash
node src/main/js/electron/test/frontend_service_runtime.test.js
npm --prefix src/main/js/electron test -- --runInBand
```

Result:

- Frontend Service runtime harness passed.
- Electron default test runner passed and discovered
  `test/frontend_service_runtime.test.js`.

## Contract Coverage

The frontend Service contract now has an executable regression harness in
addition to static Python source checks. This makes the callback semantics safer
to preserve while the old frontend is incrementally refactored.

## Known Gaps

- The harness uses Node VM with controlled globals; it is not a browser, jsdom,
  or real jQuery execution environment. A later Electron renderer smoke covers
  a representative Service subset in a hidden BrowserWindow.
- It preserves legacy callback semantics and does not redesign the response API.
- DOM-level workflows still need browser-backed coverage before large frontend
  rewrites.
