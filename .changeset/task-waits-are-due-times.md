---
'ugas': patch
---

[Changed] An ability's waits are due at exact times, so an ability no longer runs differently with a different update step (§10.7).

- **A `WaitDelay` completes at its due time** (rule 7): its activation time plus `Duration`, not "the first update at which" that time has passed. The tasks after it activate at the due time, so an Effect they apply starts then and a later `WaitDelay` is due from then. An ability MUST produce the same result for one update of 1.0 as for ten of 0.1, which §9.3 already required of an Effect.
- **Order at one instant** (new rule 8): a wait due at an instant completes after the calls made at that instant from outside the sequence (applications, removals, activations, cancellations) and before the periodic executions and expiries due at it. Waits due together complete in the order they began waiting. §9.3 rule 4 points to it.
- **Waits on a condition** (new rule 9): `WaitTagAdded` and `WaitTagRemoved` complete immediately after the event that meets their condition, before the next event is processed.

[Changed] An activation can carry a target: `TryActivateAbility(handle, target?)` (§4.5). §8.3 and §10.8 already read "the target the activation names", and the call had no way to give one. §10.8 now also says what the supplied target means for `ApplyEffectToTarget`: it is the only candidate, and when it fails the filter or is out of range no target is selected. The nearest candidate is used only when the activation carries no target.

A runtime that advanced a wait by whole updates, or ran one task per update, has to change.

`conformance/engine/` gains `E05` (the phases of a heavy attack start and end at the due times of its waits, and a call made at the instant a wait is due is processed first) and `E06` (a wait due at the instant of a periodic execution completes before it). `E04` now asserts the times of its hits. `conformance/core/README.md` lists the order within one instant with waits in it, and no longer tells a scenario to stay clear of the end of a wait.
