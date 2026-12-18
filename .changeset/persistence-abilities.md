---
'ugas': patch
---

[Changed] Spec §14.2 and §13.8.3 — a save holds no ability in progress, and a prediction checkpoint is not a save.

- A snapshot holds the state the GC would have if every active attempt had been cancelled at the capture (§8.6). The capture does not change the captured GC.
- The snapshot leaves out each active attempt's `ActivationOwnedTags` effect and every instance of an effect named by a remaining `RemoveEffectFromOwner` task. Cost, cooldown and other task-applied effects stay.
- New §14.2 row: input is not captured; after a load every input is released.
- §13.8.3: a checkpoint holds everything a save holds, plus Current values and active attempts. It has no exchange format.

**Breaking for runtimes that persist state**: a snapshot taken while an ability waits no longer holds the effects that ability's cleanup tasks would remove.
