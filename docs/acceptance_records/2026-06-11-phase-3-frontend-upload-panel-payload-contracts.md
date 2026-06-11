# Phase 3 Frontend Upload Panel Payload Contracts

## Scope

- Added frontend contract helpers for reading:
  - `selectors/fileSelector.js`;
  - `toolpanel.js`;
  - `tabPanels/wfTabpanel.js`.
- Added static contracts for `fileSelector`, requiring remote browser uploads
  to build `FormData`, call the injected upload function with progress/error
  callbacks, and report uploaded filenames through the selector callback.
- Added static contracts for local Electron file selection and text metafile
  handling, preserving absolute-path propagation and comment-line filtering.
- Added static contracts requiring all 13 workflow file selectors to use
  `service.upload_form_data` and the correct dataset or light-curve change
  callback.
- Added static contracts for upload follow-up workflow routing:
  - source, background, and GTI uploads request dataset schema;
  - RMF uploads apply the RMF file before refreshing schema;
  - light-curve uploads request headers before plot creation;
  - multi-file uploads append datasets before schema refresh;
  - RMF follow-up refreshes schema, updates RMF state, recreates RMF plots, and
    hides RMF upload buttons.
- Preserved frontend and backend runtime behavior.

## Commands

```bash
python -m py_compile src/test/python/test/api/test_frontend_contract.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_frontend_contract.py -q
conda run -n dave-dev python -m pytest src/test/python/test/api/test_endpoint_contracts.py src/test/python/test/api/test_frontend_contract.py -q
conda run -n dave-dev python -m pytest src/test/python/test/api -q
git diff --check
```

Result:

- Frontend contract tests passed: 37 passed, 2 warnings.
- Endpoint plus frontend contract tests passed: 530 passed, 2 warnings.
- Full API test suite passed: 594 passed, 12 warnings.

## Contract Coverage

Frontend contract tests now fail when upload/file-selection code:

- bypasses the `Service.upload_form_data` boundary;
- drops FormData, progress, or error handling for remote uploads;
- stops propagating local Electron file paths or text metafile contents;
- stops routing uploaded files to schema, header, append, or RMF follow-up
  requests.

## Known Gaps

- These tests parse frontend source files; they do not execute browser or
  Electron upload flows.
- The contract verifies upload wiring, not drag-and-drop behavior or rendered
  selector state.
- A browser-level or Electron-level GUI smoke test is still needed for complete
  upload workflow validation.
