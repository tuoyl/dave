# Phase 4 Electron Local File URL Helper

Date: 2026-06-11

## Scope

- Added `ServerRuntime.buildLocalFileUrl(baseDir, relativePath)` for Electron local file URLs.
- Updated splash window loading to use the helper instead of raw `"file://" + __dirname + splash_path` concatenation.
- Preserved the legacy splash path semantics where paths such as `/../../resources/templates/splash_page.html` are resolved relative to the Electron directory.
- Covered URL encoding for spaces, slash normalization, and invalid input diagnostics.

## Verification

```bash
node --check src/main/js/electron/server_runtime.js
node --check src/main/js/electron/main.js
node --check src/main/js/electron/test/server_runtime.test.js
node src/main/js/electron/test/server_runtime.test.js
npm --prefix src/main/js/electron test
conda run -n dave-dev python -m pytest src/test/python/test/api/test_frontend_contract.py -q
npm --prefix src/main/js/electron run smoke-app-startup
npm --prefix src/main/js/electron run smoke-preload
git diff --check
```

Results:

- `server_runtime`, `main.js`, and `server_runtime.test.js` syntax checks passed.
- `node src/main/js/electron/test/server_runtime.test.js`: passed.
- `npm --prefix src/main/js/electron test`: passed.
- `conda run -n dave-dev python -m pytest src/test/python/test/api/test_frontend_contract.py -q`: 37 passed, 2 warnings.
- `npm --prefix src/main/js/electron run smoke-app-startup`: passed.
- `npm --prefix src/main/js/electron run smoke-preload`: passed.
- `git diff --check`: passed.

## Known Gaps

- This does not change Electron dependencies or the legacy splash page implementation.
- Cross-platform packaged app validation is still deferred to the release and distribution phase.
