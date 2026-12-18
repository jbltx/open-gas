---
'ugas': patch
---

[Changed] Spec §14 — a save is faithful, and an effect record says exactly what it holds.

- §14.1 states the continuation rule: capture, restore and continue gives the same later events as capture and continue. Active abilities, host state and the random draws of periodic executions after a load are outside it.
- §14.3 records are in activation order: running instances in the order they became active, then waiting ones. Each instance has its own record; `InstanceCount` is gone.
- §14.3.2 is now Provenance. `InstigatorGC` is present exactly when an instigator exists at capture, and absent never means self. `SourceAbility` is written whenever there is one. No record must carry provenance and a load never discards one. `Gameplay.Effect.Persistent` is only a mark for a title's own filter.
- `ExecutionCount` counts scheduled executions only, not the execution on application.
- `CapturedAttributes` is keyed by side, then name: `{Source: {...}, Target: {...}}`.
- New record field `SourceLastValues` keeps the last value of a live `Source` magnitude whose instigator is another GC.
- Handles are decimal strings of a positive integer and are never reissued, a restore included. New snapshot field `LastEffectHandle`. `CaptureTimestamp` is optional.
- Numbers in a snapshot read back to the same binary64 value.
- A capture requested while an operation is open (a callback, a wait's continuation, a `RunInSequence` hand-over) is refused and changes nothing; the runtime never finishes the open work early to capture.
- Waiting records are grouped by queue, queues in the order of their running instances, then by `QueueIndex`.

**Breaking for runtimes that persist state**: a record no longer has `InstanceCount`, `CapturedAttributes` is nested by side, `ExecutionCount` no longer counts the execution on application, records follow activation order, a region-applied record has no `InstigatorGC`, and a capture from inside an operation is refused.
