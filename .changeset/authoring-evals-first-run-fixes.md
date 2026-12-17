---
'ugas': patch
---

[Fixed] Three grader defects found by the first agent runs of the authoring evals, and the protocol gap behind them.

- `scripts/run_authoring_evals.py` accepted any text as the version in a `$schema` URL, so `latest`, `<UGAS_VERSION>` and invented releases passed. An output must now name the version being graded, spelled as the site publishes it (`v1.0.0-draft.15`): this checkout's, or the one given with the new `--ugas-version`. The JSON report records it.
- The core scenario adapter (`scripts/run_core_conformance.py`) refused a controller whose startup `ActiveEffects` entry carried anything beyond `EffectClass`, such as `Level: 1` or `DurationPolicy: Infinite`. §4.2 says a configuration entry needs only its `EffectClass` and that snapshot fields are ignored when a controller is created from a configuration, so the adapter now reads `EffectClass` and ignores the rest. `conformance/core/README.md` says so.
- `evals/authoring/README.md` states what an agent's environment must allow (reaching `ugas.jbltx.com` and running Python), and that a result records it.
- Three tasks (`arena-brawler`, `stun-immunity`, `knight-loadout`) required the tag a controller always has to be written in `OwnedTags`. The prompts ask for the tag, not for the field, and an agent granted it with an Infinite startup effect. The behaviour checks already read the tag at time 0, so the `OwnedTags` requirement is removed.
