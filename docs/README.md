# DAVE Maintenance Documentation

This directory contains the maintenance harness for DAVE. It is written for
human maintainers and coding agents that need to modernize the project without
losing scientific behavior.

## Documents

- [development_refactor_harness.md](development_refactor_harness.md)
  defines the development workflow, refactor phases, ownership boundaries, and
  definition of done.
- [testing_acceptance_harness.md](testing_acceptance_harness.md)
  defines the test ladder, acceptance matrix, scientific regression strategy,
  and release gates.
- [agent_work_log_template.md](agent_work_log_template.md)
  is the per-session record template. Copy the template content into a dated log
  when a maintenance session changes code, dependencies, or test expectations.
- `acceptance_records/` stores dated records of baseline checks, known failures,
  and acceptance evidence for nontrivial maintenance steps.

## Modern Development Bootstrap

The legacy environment remains in `setup/environment.yml` for historical
reference. New maintenance work should use the modern development environment:

```bash
conda env create -f setup/environment-dev.yml
conda activate dave-dev
python -m pytest src/test/python --collect-only -q
python -m pytest src/test/python -q
```

For phase-specific maintenance gates, use the aggregate harnesses from the repo
root:

```bash
python tools/run_science_regression_checks.py
python tools/run_api_contract_checks.py
DAVE_PYTHON_COMMAND=/path/to/dave-python npm --prefix src/main/js/electron run smoke-phase4
```

If the shell's default `python` is not the active DAVE development
environment, pass the intended interpreter through the aggregate runner:

```bash
/path/to/dave-python tools/run_science_regression_checks.py --python /path/to/dave-python
/path/to/dave-python tools/run_api_contract_checks.py --python /path/to/dave-python
```

`setup/environment-dev.yml` keeps conda responsible for Python and `libmagic`;
Python package dependencies are installed through pip inside the environment.
This keeps the initial solver surface small while DAVE is being revived.

For an existing Python environment, `setup/requirements-dev.txt` provides a
pip-only fallback:

```bash
python -m pip install -r setup/requirements-dev.txt
python -m pytest src/test/python --collect-only -q
```

The default development dependency set intentionally excludes `numba`. Install
it from conda if you need accelerated Stingray paths:

```bash
conda install -c conda-forge numba
```

## Electron Upgrade Runtime

The checked-in Electron package is still the locked legacy baseline. Before a
dedicated Electron dependency upgrade changes `package.json` or lock metadata,
run the Node/npm gate from the repo root:

```bash
npm --prefix src/main/js/electron run check-node-runtime
```

This gate targets the Node.js line embedded by the current supported Electron
stable releases. It is expected to fail in the legacy Node 7/npm 4 environment
and should pass only after activating a modern Node/npm runtime for the Electron
upgrade slice.

For development runs that need to avoid editing `config.js`, the Electron shell
accepts environment overrides such as:

```bash
DAVE_ELECTRON_PYTHON_COMMAND=/path/to/python \
DAVE_ELECTRON_PYTHON_URL=http://127.0.0.1:5001 \
DAVE_ELECTRON_LOG_PATH=/tmp/dave-flaskserver.log \
npm --prefix src/main/js/electron start
```

## Project Facts To Preserve

DAVE currently has three major surfaces:

- A local Python Flask server with endpoints in `src/main/python/server.py`.
- A browser GUI using jQuery, Bootstrap, Plotly, and custom scripts under
  `src/main/resources/static/scripts/`.
- An Electron wrapper under `src/main/js/electron/` that starts the Python
  server and opens the GUI.

The historical environment is very old:

- `setup/environment.yml` pins Python 3.5.1, Flask 0.10.1, NumPy 1.11.0, and
  Astropy 1.2.1.
- `setup/setup.bash` checks out a 2017 Stingray commit and copies built
  packages into `src/main/python`.
- `src/main/js/electron/package.json` pins Electron 1.8.8.

The local sibling Stingray repository currently requires Python `>=3.8`.
Modernization must account for this before DAVE can track current Stingray.

## Maintenance Strategy

The safe path is:

1. Make the development and test environment reproducible.
2. Establish regression tests around current behavior.
3. Isolate Stingray API calls behind a DAVE adapter.
4. Modernize Flask and Python packaging.
5. Modernize Electron and browser dependencies.
6. Improve the UI only after API behavior is covered.

Do not start by rewriting the frontend. The browser API client in
`service.js` already gives the project a useful compatibility boundary.
