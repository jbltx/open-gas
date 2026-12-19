---
'ugas': patch
---

[Changed] Spec §14 — handles, world capture and load checks a runtime found open in the persistence text.

- **Handles.** A runtime-generated effect takes no handle and is not addressable by handle (§9.9): an ability spec keeps its owned-tags effect as `ActiveOwnedTagsEffect`, a runtime-internal reference (was `ActiveOwnedTagsHandle`), and a load does not move `LastEffectHandle`. Grant handles are saved too: `GCSnapshot.LastGrantHandle` and `ActiveEffectRecord.GrantHandles`, both optional, written like effect handles.
- **Capture.** Closing the instant and refusing a capture inside an open operation are told apart. A capture is refused when an instigator exists but has no stable identity. `CurrentValue` and `SourceLastValues` copies are of the saved state; a world capture computes it for the whole world at once.
- **Load.** A lone restore checks cycles on the world as it would be after the restore, transitively. `malformed` gains a running record after a waiting one, `ActivationOrder` on some but not all running records, a grant handle used twice, and a `LastGrantHandle` below a grant handle.
- **World save.** `Controller` and `Team` are not written on a placement and ignored there.
- **Schemas.** Decimal strings are canonical (no leading zero): stream `State` and `Increment`, and every grant handle.

**Breaking for runtimes that persist state**: generated effects no longer take handles, four more cases refuse a load as `malformed`, and a decimal string with a leading zero no longer validates.
