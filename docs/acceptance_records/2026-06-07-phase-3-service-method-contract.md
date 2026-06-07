# Phase 3 Service Method Contract Slice

## Context

- Date: 2026-06-07
- Branch: `revive/refactor-foundation`
- Scope: Frontend `Service` API boundary hygiene.

## Changes Made

- Removed the duplicate `request_fit_powerspectrum_result` method definition
  from `service.js`.
- Added a Python frontend contract test that scans `service.js` and rejects
  duplicate `Service` method names.

## Compatibility Impact

Affected workflows:

- Frontend service method registration.

Behavior changed:

- No user-visible behavior should change. The duplicate method body was
  identical to the earlier definition and only overwrote it at runtime.

## Tests And Checks

Commands run:

```bash
python -m py_compile src/test/python/test/api/test_frontend_contract.py
conda run -n dave-dev python -m pytest src/test/python/test/api/test_frontend_contract.py -q
python - <<'PY'
from collections import Counter
from pathlib import Path
import re
source = Path('src/main/resources/static/scripts/service.js').read_text()
methods = re.findall(r'this\.([A-Za-z0-9_]+)\s*=\s*function', source)
print([name for name, count in Counter(methods).items() if count > 1])
PY
conda run -n dave-dev python -m pytest src/test/python/test/api -q
conda run -n dave-dev python -m pytest src/test/python -q
```

Results:

- Frontend contract tests: 5 passed, 2 warnings in 3.85s.
- Duplicate method scan: [].
- API tests: 85 passed, 12 warnings in 18.58s.
- Full Python suite: 126 passed, 16 warnings in 70.12s.

## Residual Risk

- This is still static contract coverage. Browser-level JavaScript execution
  and GUI interaction tests remain Phase 5 work.
