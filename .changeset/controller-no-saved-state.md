---
'ugas': patch
---

[Changed] A controller definition is configuration only (§4.6). The `gameplay_controller` schema no longer doubles as a save, so there is one way to write saved state: a `gc_snapshot` or `world_save` document (§14).

- **Breaking.** `gameplay_controller` drops `CurrentValue` on attributes, `Handle` and `bIsActive` on granted abilities, the top-level `bIsActive` and `ActiveActionSets`, and every `ActiveEffects` field but `EffectClass` and `Level` (`Handle`, `DurationPolicy`, `RemainingDuration`, `InstanceCount`, `ExecutionPolicyState`, `InstigatorGC`, `SourceAbility`, `PeriodicState`, `CapturedAttributes`, `SetByCallerMagnitudes`); saved state now goes in a `gc_snapshot` (one controller) or a `world_save` (a world).
- **Packs and fixtures.** The `action` and `rpg` packs list Base Values only; their comments still give the Current Values the hero starts with. `conformance/valid/controller_snapshot.yaml` is removed (`gc_snapshot_full.json` covers it), and `conformance/invalid/controller_current_value.yaml` pins the refusal.
- **Reference checker.** It no longer reads the removed controller fields.
