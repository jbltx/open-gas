---
'ugas': patch
---

The authoring skills check cross-entity references without Node, and `ugas-schema-author` ships a validator of its own.

In the first authoring eval runs no agent installed `@ugas/spec`, so the reference check was skipped in almost every run, and every remaining Opus failure was a reference the check would have reported (a tag with no registry, an `InputID` naming no input action).

- `validate_dir.py` runs the reference check with `check_references.py`, a generated copy of `scripts/check_example_references.py` that ships beside it. It needs Python with PyYAML and jsonschema, and no Node or npm package.
- `ugas-schema-author` ships the same two scripts, so it validates in a project where `gameplay-creator-assistant` is not installed.
- `validate_dir.py` names itself when it fetches the bundle. The site answers urllib's default client with HTTP 403, so the fetch never worked.
- A missing `$schema` is reported as a failure with what to write, where the run used to stop with "no schema bundle".
- The skills say to write the version exactly as `versions.json` spells it, and no longer show `v1.0.0-draft.4` as an example, which agents copied.
- The missing registry message says what is missing: "tags are used but there is no tag registry (a gameplay_tag document) to declare them", in both the Python checker and `checkReferences`.
- `scripts/sync_skill_scripts.py` writes the copies and `--check` fails CI when one drifts.
