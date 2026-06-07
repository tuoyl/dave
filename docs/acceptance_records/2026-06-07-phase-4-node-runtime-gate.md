# Phase 4 Node Runtime Gate Slice

## Scope

- Added an Electron upgrade Node/npm runtime gate.
- Added unit coverage for version parsing, runtime comparisons, environment
  overrides, missing runtime diagnostics, and report formatting.
- Added `npm run check-node-runtime` as a dedicated pre-upgrade check.
- Documented that the current Electron 1.8 dependency baseline remains legacy
  until a separate dependency upgrade slice changes package metadata.

## Commands

```bash
node --check src/main/js/electron/node_runtime.js
node --check src/main/js/electron/test/node_runtime.test.js
node src/main/js/electron/test/node_runtime.test.js
npm --prefix src/main/js/electron test
npm --prefix src/main/js/electron run check-node-runtime
DAVE_ELECTRON_TARGET_NODE_VERSION=7.9.0 DAVE_ELECTRON_TARGET_NPM_VERSION=4.2.0 npm --prefix src/main/js/electron run check-node-runtime
python -m pytest src/test/python/test/api/test_frontend_contract.py -q
conda run -n dave-dev python -m pytest src/test/python/test/api/test_frontend_contract.py -q
npm --prefix src/main/js/electron run check-electron-runtime
git diff --check
```

## Runtime Target Sources

- Electron releases on 2026-06-07 list the current supported stable lines on
  Node `24.15.0`: <https://releases.electronjs.org/>
- The Node.js release schedule lists Node 24 as Active LTS through 2026-10-20
  and supported through 2028-04-30:
  <https://github.com/nodejs/Release#release-schedule>

Expected current result:

- The syntax checks and `npm test` should pass under the legacy local Node
  runtime.
- `check-node-runtime` fails under the current Node 7/npm 4 runtime and reports
  the required Node `>=24.15.0` and npm `>=11.0.0` targets.
- The same gate passes when the target versions are temporarily overridden to
  the current legacy runtime, proving the CLI path and environment overrides.
- The default `python` command failed because it resolved to pytest 6.2.5 while
  `pyproject.toml` requires pytest 7. The documented `dave-dev` environment
  passed the frontend contract test.

## Scientific Coverage

No scientific workflow changed. This slice only affects Electron maintenance
tooling and documentation.

## Known Gaps

- This does not upgrade Electron.
- The actual dependency upgrade still needs a dedicated slice that changes
  `package.json`, regenerates lock metadata with the selected modern npm, and
  reruns the Electron smoke checks.
