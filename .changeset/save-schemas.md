---
'ugas': patch
---

[Added] A save is a document with a schema (§14). `schemas/gc_snapshot.json` describes the saved state of one Gameplay Controller and `schemas/world_save.json` the saved state of a world, each with its YAML twin, in Appendix B and in the schema bundle. They are state documents: a runtime writes them, no author does.

- **What the schemas check.** Every field of §14.2, §14.3 and §14.6 with its type, closed objects, handles as decimal strings, `RemainingDuration` above zero, `RemainingDuration` present exactly on a `HasDuration` record, random stream `State` and `Increment` as decimal strings with an odd `Increment`, and a waiting record with no progress, no `ActivationOrder` and `Draws` 0. In a world save, every running record carries an `ActivationOrder`. Checks that need game data or compare records stay with the runtime (§14.4.1).
- **One body, checked equal.** `world_save` repeats the `gc_snapshot` body, and `scripts/compare_schema_definitions.py` fails when the copy differs.
- **Corpus.** 5 valid and 27 invalid save fixtures in `conformance/`, each invalid one with exactly one fault.
- **§14.2** says which components a snapshot must contain (region memberships only when the GC is a member of a region) and names the two schemas.
- The reference checker, its TypeScript twin and `@ugas/spec` know the two new document kinds; no reference rule reads them yet.
