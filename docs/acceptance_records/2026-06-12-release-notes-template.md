# Release Notes Template

## Scope

- Added `docs/release_notes_template.md`.
- Linked the template from the release gate in
  `docs/testing_acceptance_harness.md`.
- Added a maintenance harness doc test requiring the template to cover:
  - dependency upgrades;
  - API changes;
  - scientific behavior changes;
  - GUI and packaging changes;
  - verification commands;
  - known gaps.
- Did not change runtime behavior.

## Commands

```bash
conda run -n dave-dev python -m pytest src/test/python/test/tools/test_maintenance_harness_docs.py -q
```

Result:

- Maintenance harness docs test passed.
- API contract aggregate passed.

## Contract Coverage

Release-candidate notes now have a checked template matching the documented
release gate disclosures.

## Known Gaps

- The template does not prove release notes are complete for a given release.
  Final release review still needs maintainer judgment and packaged-app
  validation evidence.
