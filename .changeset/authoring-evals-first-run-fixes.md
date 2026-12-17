---
'ugas': patch
---

[Fixed] Two grader defects found by the first agent runs of the authoring evals, and the protocol gap behind them.

- `scripts/run_authoring_evals.py` accepted any text as the version in a `$schema` URL, so `latest`, `<UGAS_VERSION>` and invented releases passed. An output must now name the version being graded, spelled as the site publishes it (`v1.0.0-draft.15`): this checkout's, or the one given with the new `--ugas-version`. The JSON report records it.
- The core scenario adapter (`scripts/run_core_conformance.py`) refused a controller whose startup `ActiveEffects` entry states a `Level`, which is valid and changes nothing there, since a level-dependent magnitude is a curve and curves are refused. `Level` is now accepted; any other extra field on an entry is still refused. `conformance/core/README.md` says so.
- `evals/authoring/README.md` states what an agent's environment must allow (reaching `ugas.jbltx.com` and running Python), and that a result records it.
