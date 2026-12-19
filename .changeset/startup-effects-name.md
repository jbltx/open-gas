---
'ugas': patch
---

[Changed] A controller configuration's startup effects are `StartupEffects`, and a scene placement's `StartupEffects` take the same entries (§4.6, §18.2). **Breaking**: `gameplay_controller.ActiveEffects` is now `StartupEffects` and the old key is refused; a placement's `StartupEffects` is a list of `{EffectClass, Level?}` (`Level` 1 when absent) instead of a list of effect names; in the core conformance format, a world configuration's `active_effects` is now `startup_effects`, and an inline scene placement's `StartupEffects` takes the new entries. The order of application is unchanged, and §4.6 now states it with a pointer to §18.2. `GCSnapshot.ActiveEffects` (§14) keeps its name: it lists a save's running instances.
