# Phase 3 Frontend Service Direct Wrapper Runtime

## Scope

- Extended `src/main/js/electron/test/frontend_service_runtime.test.js` to
  execute more direct legacy Service wrappers.
- Added runtime checks for:
  - `upload_form_data` success, error, form payload, cache/content flags, and
    progress listener registration;
  - `get_dataset_header` GET payload and shared success/failure callback;
  - `apply_rmf_file_to_dataset` GET payload and shared success/failure callback.
- This closes the runtime coverage gap between the earlier static Service
  response contract and the first Node VM Service harness.
- Did not change `service.js` behavior.

## Commands

```bash
node src/main/js/electron/test/frontend_service_runtime.test.js
```

Result:

- Frontend Service runtime harness passed with the added direct-wrapper checks.

## Contract Coverage

The executable frontend Service harness now covers the direct wrapper callback
families previously protected only by static source parsing.

## Known Gaps

- The Node VM harness still uses controlled globals. A later Electron renderer
  smoke covers a representative Service subset in a hidden BrowserWindow.
- DOM-level upload panel workflows still need browser-backed coverage before
  large frontend rewrites.
