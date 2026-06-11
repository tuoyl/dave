# Phase 4 Electron Window Options Helper

Date: 2026-06-11

## Scope

- Added `electron_window_options.js` as a testable BrowserWindow options boundary.
- Kept the existing window size, icon setting, preload bridge path, and `nodeIntegration: false`.
- Preserved the `DAVE_ELECTRON_HIDE_WINDOW=1` smoke-test hook.
- Added Node unit coverage and wired it into the default Electron `npm test`.
- Updated the frontend contract test to check the new BrowserWindow options boundary.

## Verification

```bash
node --check src/main/js/electron/electron_window_options.js
node --check src/main/js/electron/test/electron_window_options.test.js
node --check src/main/js/electron/main.js
node -e "JSON.parse(require('fs').readFileSync('src/main/js/electron/package.json', 'utf8')); console.log('package json ok')"
node src/main/js/electron/test/electron_window_options.test.js
npm --prefix src/main/js/electron test
python -m py_compile src/test/python/test/api/test_frontend_contract.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_frontend_contract.py -q
npm --prefix src/main/js/electron run smoke-app-startup
npm --prefix src/main/js/electron run smoke-preload
git diff --check
```

Results:

- New Electron window-options syntax and unit checks passed.
- `package.json` parsed successfully.
- `npm --prefix src/main/js/electron test`: passed.
- `python -m py_compile src/test/python/test/api/test_frontend_contract.py`: passed.
- `conda run -n dave-dev python -m pytest src/test/python/test/api/test_frontend_contract.py -q`: 37 passed, 2 warnings.
- `npm --prefix src/main/js/electron run smoke-app-startup`: passed.
- `npm --prefix src/main/js/electron run smoke-preload`: passed.
- `git diff --check`: passed.

## Known Gaps

- This preserves the legacy Electron version and BrowserWindow behavior; it does not enable `contextIsolation` yet.
- Packaged-app window behavior still needs release-phase validation on target platforms.
