---
'ugas': patch
---

[Fixed] Three points the JavaScript runtime found open are now stated, and the reference simulator follows the first.

- **An initial Base Value is not a write (§5.2).** The value an Attribute starts with is stored as given, even outside its bounds; reads are clamped and the first write re-clamps. The simulator used to clamp every Base Value when it built the world, which made a `Health` of 100 under a `MaxHealth` of 80 lose 20 before the startup effect that raises `MaxHealth` was applied. Core scenarios `B15` and `B16` pin it.
- **A queued instance is ordered from when it starts running (§9.3 rule 4, §5.3, §9.6).** Wherever effects are ordered by when they were applied, an instance that waited in a `RunInSequence` queue counts from the moment it becomes the running instance. `X20` pins it for executions at one instant and `X21` for an `Override` tie.
- **`RunInMerge` never mixes duration policies (§9.6).** One effect has one `DurationPolicy`, so an `Infinite` application never meets a timed instance.

The core corpus has 91 scenarios. A stale comment in the simulator about explicit removals is gone.
