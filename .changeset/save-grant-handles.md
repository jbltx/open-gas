---
'ugas': patch
---

[Changed] A save writes the handle of every grant, so a load keeps grant order (§14).

- `SerializedAbilityGrant.Handle` is required, and a snapshot's `GrantedAbilities` is in grant order (§8.1).
- A record has `GrantHandles` exactly when its instance is running and holds at least one grant: one handle per grant, in declaration order, skipping refused abilities. `GrantHandles` has `minItems: 1`, and the schemas refuse it on a waiting record.
- Two more load refusals: a waiting record with `GrantHandles` is `malformed`; a running record whose `GrantHandles` are not as many as the grants its effect makes is `content-mismatch`.
- `AdvanceOfflineTime` drops the grants of a record that expires in the gap and gives new grant handles to a record that starts in it.
- A restore puts the GC back on the timeline of its save: handle numbers issued after a capture may be issued again after a restore of it (§8.1, §9.9, §14.4).
- A GC kept outside the world by a world load sees every replaced instance as a GC that no longer exists (§14.6).

**Breaking for runtimes that persist state:** a grant's `Handle` is required, which reverses "optional" from the earlier follow-up; `GrantHandles` is present exactly when the running instance holds grants; a load has two more refusals; and handle numbers issued after a capture are issued again after a restore of it.
